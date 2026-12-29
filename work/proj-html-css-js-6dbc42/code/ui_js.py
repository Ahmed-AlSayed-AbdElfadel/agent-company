import csv
import json


def process_csv_posts(csv_file_path):
    posts = []
    try:
        with open(
            csv_file_path, mode="r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)
            for row in reader:
                posts.append(
                    {
                        "id": row.get("id"),
                        "title": row.get("title"),
                        "content": row.get("content"),
                    }
                )
    except FileNotFoundError:
        pass
    return json.dumps(posts, ensure_ascii=False)


def check_user_authorization(username, authorized_list):
    return username in authorized_list


if __name__ == "__main__":
    allowed_users = ["admin", "moderator", "engineer"]
    print(check_user_authorization("admin", allowed_users))


import os
