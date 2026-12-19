import json
import os
import signal

import redis

db = redis.Redis(host='redis', port=6379)
worker = os.environ.get('HOSTNAME')
running = True


def stop(signum, frame):
    global running
    running = False


signal.signal(signal.SIGTERM, stop)
print(f'Работник {worker} запущен')

while running:
    item = db.brpop('tasks', timeout=1)
    if item is None:
        continue

    task = json.loads(item[1])
    print(f'Работник {worker}: взял задачу {task["id"]}, n = {task["n"]}')

    total = 0
    for i in range(1, task['n'] + 1):
        total += i

    result = {'id': task['id'], 'status': 'готово', 'n': task['n'],
              'sum': total, 'worker': worker}
    db.set(f'result:{task["id"]}', json.dumps(result))
    print(f'Работник {worker}: задача {task["id"]} готова, сумма: {total}')

print(f'Работник {worker} остановлен')
