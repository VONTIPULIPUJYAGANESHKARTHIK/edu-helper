from jinja2 import Environment, FileSystemLoader

env = Environment(loader=FileSystemLoader('templates'))
try:
    env.get_template('dashboard/schedule.html')
    print("Jinja template compiles successfully.")
except Exception as e:
    print("Jinja Error:", e)
