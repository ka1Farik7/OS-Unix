import json

import redis
from flask import Flask, jsonify, request

app = Flask(__name__)
app.json.ensure_ascii = False
db = redis.Redis(host='redis', port=6379)


@app.route('/task', methods=['POST'])
def add_task():
    data = request.get_json(silent=True)
    if data is None:
        return jsonify({'error': 'нужно передать JSON, например {"n": 100000}'}), 400

    n = data.get('n')
    if type(n) is not int or n < 1 or n > 10000000:
        return jsonify({'error': 'n должно быть целым числом от 1 до 10000000'}), 400

    task_id = db.incr('task_counter')
    db.lpush('tasks', json.dumps({'id': task_id, 'n': n}))
    return jsonify({'id': task_id, 'status': 'в очереди'}), 202


@app.route('/result/<int:task_id>', methods=['GET'])
def get_result(task_id):
    last_id = int(db.get('task_counter') or 0)
    if task_id < 1 or task_id > last_id:
        return jsonify({'error': 'задача не найдена'}), 404

    result = db.get(f'result:{task_id}')
    if result is None:
        return jsonify({'id': task_id, 'status': 'в обработке'})
    return jsonify(json.loads(result))


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000)
