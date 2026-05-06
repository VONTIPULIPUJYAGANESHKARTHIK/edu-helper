const str = '[{"question": "He said \\"hello\\""}]';
console.log("Original valid JSON:", str);
try {
  JSON.parse(str);
  console.log("Parsed successfully.");
} catch(e) {
  console.log("Failed to parse:", e);
}
