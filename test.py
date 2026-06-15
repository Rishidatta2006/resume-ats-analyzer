from flask import Flask

app = Flask(__name__)

@app.route('/')
def hello():
    return 'Hello! The server is working!'

if __name__ == '__main__':
    print("Starting test server...")
    print("Please open: http://localhost:3000")
    app.run(port=3000, debug=True) 