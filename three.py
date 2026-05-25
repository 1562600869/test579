#!/usr/bin/env python3
import argparse
import json
import os
import sys
from datetime import date, timedelta

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'three_things.json')


def load_data():
    if os.path.exists(DATA_FILE):
        with open(DATA_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {}


def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_today_str():
    return date.today().strftime('%Y-%m-%d')


def get_week_dates():
    today = date.today()
    monday = today - timedelta(days=today.weekday())
    return [(monday + timedelta(days=i)).strftime('%Y-%m-%d') for i in range(7)]


def cmd_set(args):
    if len(args.tasks) != 3:
        print('错误：必须恰好设置3件事', file=sys.stderr)
        return

    today = get_today_str()
    data = load_data()
    data[today] = {
        'tasks': args.tasks,
        'done': [False, False, False]
    }
    save_data(data)
    print(f'已设置{today}的三件事：')
    for i, task in enumerate(args.tasks, 1):
        print(f'  {i}. {task}')


def cmd_done(args):
    idx = args.index - 1
    if idx < 0 or idx >= 3:
        print('错误：序号必须是1、2、3', file=sys.stderr)
        sys.exit(1)

    today = get_today_str()
    data = load_data()

    if today not in data:
        print('今天还未设置三件事，请先运行 set 命令', file=sys.stderr)
        sys.exit(1)

    data[today]['done'][idx] = True
    save_data(data)
    print(f"已标记完成：{data[today]['tasks'][idx]}")


def cmd_status(args):
    today = get_today_str()
    data = load_data()

    if today not in data:
        print(f'{today}：未设置')
        return

    day_data = data[today]
    done_count = sum(day_data['done'])
    print(f'{today}（{done_count}/3 完成）：')
    for i, (task, done) in enumerate(zip(day_data['tasks'], day_data['done']), 1):
        mark = '✓' if done else ' '
        print(f'  [{mark}] {i}. {task}')


def cmd_week(args):
    week_dates = get_week_dates()
    week_names = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
    data = load_data()

    print('本周完成情况：')
    for date, name in zip(week_dates, week_names):
        if date in data:
            day_data = data[date]
            done_count = sum(day_data['done'])
            print(f'  {date} {name}：已设置，完成 {done_count}/3')
        else:
            print(f'  {date} {name}：未设置')


def main():
    parser = argparse.ArgumentParser(description='每日三件事 - 专注做好每天最重要的三件事')
    subparsers = parser.add_subparsers(dest='command', required=True)

    parser_set = subparsers.add_parser('set', help='设置今天的三件事')
    parser_set.add_argument('tasks', nargs='+', help='3件事情')

    parser_done = subparsers.add_parser('done', help='标记完成')
    parser_done.add_argument('index', type=int, help='序号（1、2、3）')

    subparsers.add_parser('status', help='查看今天状态')
    subparsers.add_parser('week', help='查看本周情况')

    args = parser.parse_args()

    if args.command == 'set':
        cmd_set(args)
    elif args.command == 'done':
        cmd_done(args)
    elif args.command == 'status':
        cmd_status(args)
    elif args.command == 'week':
        cmd_week(args)


if __name__ == '__main__':
    main()
