import os
import sys

TODO_FILE = "todo.txt"


def load_tasks():
    if not os.path.exists(TODO_FILE):
        return []
    with open(TODO_FILE, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def save_tasks(tasks):
    with open(TODO_FILE, "w", encoding="utf-8") as f:
        for task in tasks:
            f.write(task + "\n")


def show_tasks(tasks):
    if not tasks:
        print("当前没有任务。")
        return
    print("任务列表：")
    for i, task in enumerate(tasks, 1):
        print(f"  {i}. {task}")


def add_task(tasks):
    task = input("请输入任务内容：").strip()
    if task:
        tasks.append(task)
        save_tasks(tasks)
        print(f"已添加任务：{task}")
    else:
        print("任务内容不能为空！")


def delete_task(tasks):
    show_tasks(tasks)
    if not tasks:
        return
    try:
        num = int(input("请输入要删除的任务编号："))
        if 1 <= num <= len(tasks):
            removed = tasks.pop(num - 1)
            save_tasks(tasks)
            print(f"已删除任务：{removed}")
        else:
            print("编号无效，请重新选择。")
    except ValueError:
        print("请输入有效的数字编号！")


def main():
    tasks = load_tasks()
    while True:
        print("[1]查看 [2]添加 [3]删除 [4]退出")
        choice = input("请选择：").strip()

        if choice == "1":
            show_tasks(tasks)
        elif choice == "2":
            add_task(tasks)
            tasks = load_tasks()
        elif choice == "3":
            delete_task(tasks)
            tasks = load_tasks()
        elif choice == "4":
            print("感谢使用，再见！")
            sys.exit(0)
        else:
            print("无效选择，请输入 1-4。")


if __name__ == "__main__":
    main()
