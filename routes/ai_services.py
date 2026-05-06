from flask import Blueprint, request, jsonify
from models import Module, db, SavedQuiz, SavedFlashcard, SavedMindmap
from flask_login import current_user
import os, re
from dotenv import load_dotenv

load_dotenv()

try:
    from groq import Groq
    api_key = os.environ.get("GROQ_API_KEY")
    client = Groq(api_key=api_key) if api_key else None
except ImportError:
    client = None
    api_key = None

try:
    from youtube_transcript_api import YouTubeTranscriptApi
except ImportError:
    YouTubeTranscriptApi = None

ai_bp = Blueprint('ai', __name__)
MODEL = "llama-3.3-70b-versatile"

def friendly_error(e):
    """Return a clean, user-facing error string from an API exception."""
    msg = str(e)
    if "429" in msg or "RESOURCE_EXHAUSTED" in msg:
        m = re.search(r'retry in (\d+)', msg, re.IGNORECASE)
        wait = f" Retry in {m.group(1)}s." if m else ""
        return (
            "⚠️ API quota exceeded." + wait +
            " Get a free key at <a href='https://console.groq.com' target='_blank' "
            "style='color:var(--orange);text-decoration:underline'>console.groq.com</a>"
            " then update GROQ_API_KEY in your .env file."
        )
    if "403" in msg or "PERMISSION_DENIED" in msg:
        return "🔒 API key not authorised."
    if not api_key:
        return "🔑 No API key set. Add GROQ_API_KEY to your .env file."
    return f"AI error: {msg[:180]}"

def get_youtube_id(url):
    match = re.search(r"(?:v=|\/)([0-9A-Za-z_-]{11}).*", url or "")
    return match.group(1) if match else None

def ai_generate(prompt):
    """Central helper — raises on failure, caller handles."""
    if not client:
        raise RuntimeError("Groq API key not configured.")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

def ai_generate_json(prompt):
    """Helper for JSON object output using Groq json_object mode."""
    if not client:
        raise RuntimeError("Groq API key not configured.")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={"type": "json_object"}
    )
    text = response.choices[0].message.content.strip()
    
    # Robustly find JSON content even if wrapped in text or backticks
    import re as _re
    json_match = _re.search(r'\{.*\}', text, _re.DOTALL)
    if json_match:
        text = json_match.group(0)
    
    return text.strip()

def fmt(text):
    """Light HTML formatting: bold & newlines."""
    return (text
        .replace("**", "<b>", 1) if text.count("**") % 2 == 0
        else text
    ).replace("\n", "<br>")

def fmt_bold(text):
    """Replace **word** pairs with <b>word</b>."""
    import re as _re
    return _re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', text).replace('\n', '<br>')

# ─── Summarise Video ──────────────────────────────────────────────────────────
@ai_bp.route('/summarize', methods=['POST'])
def summarize_video():
    data = request.json or {}
    module = Module.query.get(data.get('module_id'))
    if not module:
        return jsonify({"error": "Module not found"}), 404

    try:
        video_id = get_youtube_id(module.youtube_url)
        transcript_text = ""
        if video_id:
            try:
                items = YouTubeTranscriptApi.get_transcript(video_id)
                transcript_text = " ".join(i['text'] for i in items)[:10000]
            except Exception:
                pass  # fallback to topic-based generation

        if transcript_text:
            prompt = (
                f"You are a friendly AI tutor. Summarise this {module.category} lecture "
                f"titled '{module.title}' in simple English. "
                f"Give 3-4 short bullet points a beginner can understand. "
                f"Transcript: {transcript_text}"
            )
        else:
            prompt = (
                f"You are a friendly AI tutor. Give a short, simple summary of what a "
                f"'{module.title}' lecture in {module.category} typically covers. "
                f"Use 3-4 bullet points. Write in plain English for a beginner."
            )

        text = ai_generate(prompt)
        return jsonify({"summary": fmt_bold(text)}), 200

    except Exception as e:
        return jsonify({"error": f"Could not generate summary. {e}"}), 500


# ─── Chatbot ──────────────────────────────────────────────────────────────────
@ai_bp.route('/chatbot', methods=['POST'])
def chatbot():
    data = request.json or {}
    query = data.get('query', '').strip()
    course = data.get('course_title', 'this course')

    if not query:
        return jsonify({"error": "No question provided."}), 400

    prompt = (
        f"You are a helpful, encouraging AI tutor for a course called '{course}'. "
        f"A student asks: '{query}'. "
        f"Answer clearly and simply. Use short sentences. Avoid jargon. "
        f"If the answer has steps, use a numbered list."
    )
    try:
        text = ai_generate(prompt)
        return jsonify({"answer": fmt_bold(text)}), 200
    except Exception as e:
        return jsonify({"error": friendly_error(e)}), 500


# ─── Generate Notes ───────────────────────────────────────────────────────────
@ai_bp.route('/notes', methods=['POST'])
def generate_notes():
    data = request.json or {}
    module = Module.query.get(data.get('module_id'))
    if not module:
        return jsonify({"error": "Module not found"}), 404

    try:
        video_id = get_youtube_id(module.youtube_url)
        transcript_text = ""
        if video_id:
            try:
                items = YouTubeTranscriptApi.get_transcript(video_id)
                transcript_text = " ".join(i['text'] for i in items)[:15000]
            except Exception:
                pass

        if transcript_text:
            prompt = (
                f"Create clear, well-structured study notes for this {module.category} "
                f"video titled '{module.title}'. Use HTML: <h3> for headings, "
                f"<ul><li> for lists, <strong> for key terms. "
                f"Transcript: {transcript_text}"
            )
        else:
            prompt = (
                f"Create clear, well-structured study notes for a lecture titled "
                f"'{module.title}' in {module.category}. Use HTML: <h3> for headings, "
                f"<ul><li> for lists, <strong> for key terms. "
                f"Cover the main concepts, key definitions, and 3-5 takeaways."
            )

        text = ai_generate(prompt)
        return jsonify({"notes": text}), 200

    except Exception as e:
        return jsonify({"error": friendly_error(e)}), 500


# ─── AI Study Schedule ────────────────────────────────────────────────────────
@ai_bp.route('/schedule', methods=['GET'])
def generate_schedule():
    try:
        from flask_login import current_user
        from models import Progress, Module
        
        # Fetch the student's in-progress or not-started modules
        my_progress = Progress.query.filter_by(student_id=current_user.student_id).all()
        completed_ids = [p.module_id for p in my_progress if p.status == 'completed']
        modules = Module.query.all()
        pending = [m.title for m in modules if m.module_id not in completed_ids]
        
        # Determine topics for the schedule
        if pending:
            topics = ", ".join(pending[:3]) # take up to 3 pending modules
        else:
            topics = "Advanced Web Development, AI Basics, and Database Design" # fallback
            
        prompt = (
            f"You are a friendly academic advisor. Create a realistic 3-day study schedule "
            f"for a student who needs to study the following topics: {topics}. "
            "Output ONLY an HTML snippet using this structure for each day:\n"
            "<div style='margin-bottom:16px;padding:16px;background:rgba(74,222,128,0.06);"
            "border:1px solid rgba(74,222,128,0.15);border-radius:14px;'>"
            "<div style='font-size:13px;font-weight:700;color:#4ade80;margin-bottom:6px;'>"
            "Day N — Topic</div>"
            "<div style='font-size:13px;color:#8a9e8a;line-height:1.7;'>Action plan here.</div>"
            "</div>\n"
            "Keep each day's plan to 2-3 short sentences. No extra text outside the HTML."
        )
        text = ai_generate(prompt)
        clean = text.replace("```html", "").replace("```", "").strip()
        return jsonify({"schedule_html": clean}), 200

    except Exception as e:
        return jsonify({"error": friendly_error(e)}), 500

# ─── AI Quiz ──────────────────────────────────────────────────────────────────
@ai_bp.route('/quiz', methods=['POST'])
def generate_quiz():
    import json as _json
    data = request.json or {}
    topic = data.get('topic', '').strip()
    module_id = data.get('module_id')
    if module_id:
        module = Module.query.get(module_id)
        if module:
            topic = f"{module.title} ({module.category})"
    if not topic:
        return jsonify({"error": "Please provide a topic."}), 400
    prompt = (
        f"Generate exactly 5 multiple-choice quiz questions about '{topic}'. "
        "Return ONLY a valid JSON object with a single key 'questions' containing an array of objects. "
        "Each object MUST have exactly these 4 keys: "
        "'question' (the question text), "
        "'options' (an array of exactly 4 strings, each starting with 'A. ', 'B. ', 'C. ', or 'D. '), "
        "'answer' (the exact string of the correct option as it appears in the options array), "
        "'explanation' (a one-sentence explanation of why it is correct)."
    )
    try:
        text = ai_generate_json(prompt)
        parsed = _json.loads(text)
        raw_questions = parsed.get("questions", [])
        
        # Robust validation and cleanup
        questions = []
        for q in raw_questions:
            if not isinstance(q, dict):
                continue
                
            # Fallback for hallucinated keys
            if "options" not in q and "choices" in q:
                q["options"] = q["choices"]
            
            # Ensure options exist, is a list, and has at least 2 items
            if "options" not in q or not isinstance(q["options"], list) or len(q["options"]) < 2:
                q["options"] = ["A. True", "B. False", "C. Not Sure", "D. None of the above"]
                
            # Fallback for answer
            if "answer" not in q:
                q["answer"] = q["options"][0]
                
            # Filter out totally broken questions
            if "question" in q and isinstance(q["question"], str) and len(q["question"].strip()) > 2:
                questions.append(q)
                
        if not questions:
            raise ValueError("AI failed to generate any valid questions. Please try a different topic.")
        
        # Save to database if user is a student
        if current_user.is_authenticated and hasattr(current_user, 'student_id'):
            saved = SavedQuiz(
                student_id=current_user.student_id,
                module_id=module_id if module_id else None,
                topic=topic[:200],
                questions=_json.dumps(questions)
            )
            db.session.add(saved)
            db.session.commit()
            
        return jsonify({"questions": questions}), 200
    except Exception as e:
        return jsonify({"error": friendly_error(e)}), 500


# ─── AI Flashcards ────────────────────────────────────────────────────────────
@ai_bp.route('/flashcards', methods=['POST'])
def generate_flashcards():
    import json as _json
    data = request.json or {}
    topic = data.get('topic', '').strip()
    module_id = data.get('module_id')
    if module_id:
        module = Module.query.get(module_id)
        if module:
            topic = f"{module.title} ({module.category})"
    if not topic:
        return jsonify({"error": "Please provide a topic."}), 400
    prompt = (
        f"Generate exactly 8 flashcards for studying '{topic}'. "
        "Return ONLY a valid JSON object with a single key 'cards' containing an array of objects. "
        "Each object MUST have exactly these 2 keys: "
        "'front' (a concise term, concept, or question) and "
        "'back' (a clear, 1-3 sentence explanation or definition)."
    )
    try:
        text = ai_generate_json(prompt)
        parsed = _json.loads(text)
        raw_cards = parsed.get("cards", [])
        
        # Robust validation and cleanup
        cards = []
        for c in raw_cards:
            if "front" not in c and "term" in c:
                c["front"] = c["term"]
            if "back" not in c and "definition" in c:
                c["back"] = c["definition"]
                
            if "front" in c and "back" in c and isinstance(c["front"], str) and isinstance(c["back"], str):
                cards.append(c)
                
        if not cards:
            raise ValueError("AI failed to generate any valid flashcards.")
        # Save to database if user is a student
        if current_user.is_authenticated and hasattr(current_user, 'student_id'):
            saved = SavedFlashcard(
                student_id=current_user.student_id,
                module_id=module_id if module_id else None,
                topic=topic[:200],
                cards=_json.dumps(cards)
            )
            db.session.add(saved)
            db.session.commit()
            
        return jsonify({"cards": cards}), 200
    except Exception as e:
        return jsonify({"error": friendly_error(e)}), 500


# ─── AI Mind Map ──────────────────────────────────────────────────────────────
@ai_bp.route('/mindmap', methods=['POST'])
def generate_mindmap():
    import json as _json
    data = request.json or {}
    topic = data.get('topic', '').strip()
    module_id = data.get('module_id')
    if module_id:
        module = Module.query.get(module_id)
        if module:
            topic = module.title
    if not topic:
        return jsonify({"error": "Please provide a topic."}), 400
    prompt = (
        f"Create a mind map for '{topic}'. "
        f"Return ONLY a valid JSON object with a single key 'tree' containing the root object. "
        f"The root object has 'label' and 'children' array. Each child has 'label' and optional 'children' (max 2 levels). "
        f"4-6 main branches, 2-3 sub-topics each. Labels max 5 words. "
        f"Example: {{\"tree\": {{\"label\":\"Topic\",\"children\":[{{\"label\":\"Branch\",\"children\":[{{\"label\":\"Sub\"}}]}}]}}}}"
    )
    try:
        text = ai_generate_json(prompt)
        parsed = _json.loads(text)
        tree = parsed.get("tree", {})
        
        # Save to database if user is a student
        if current_user.is_authenticated and hasattr(current_user, 'student_id'):
            saved = SavedMindmap(
                student_id=current_user.student_id,
                module_id=module_id if module_id else None,
                topic=topic[:200],
                tree_data=_json.dumps(tree)
            )
            db.session.add(saved)
            db.session.commit()
            
        return jsonify({"tree": tree}), 200
    except Exception as e:
        return jsonify({"error": friendly_error(e)}), 500
