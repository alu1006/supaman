from supabase import create_client, Client

SUPABASE_URL = "https://ctdohououclbfwvhqmwc.supabase.co"
SUPABASE_ANON_KEY = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJpc3MiOiJzdXBhYmFzZSIsInJlZiI6ImN0ZG9ob3VvdWNsYmZ3dmhxbXdjIiwicm9sZSI6ImFub24iLCJpYXQiOjE3NjU4MzE0ODgsImV4cCI6MjA4MTQwNzQ4OH0.bjmqDa3f8phEqoiGozNf8r6UFqHqE9i_WozBZx3NPOI"
supabase: Client = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)

TABLE = "submissions"

def submit_homework(student_name: str, class_name: str, assignment: str):
    # 不傳 submitted_at，讓資料庫自動 now()
    payload = {
        "student_name": student_name,
        "class": class_name,
        "assignment": assignment
    }
    res = supabase.table(TABLE).insert(payload).execute()
    return res.data

def list_submissions(assignment: str | None = None):
    q = supabase.table(TABLE).select("id,student_name,class,assignment,submitted_at").order("submitted_at", desc=True)
    if assignment:
        q = q.eq("assignment", assignment)
    res = q.execute()
    return res.data

def main():
    while True:
        print("\n=== 作業繳交系統 ===")
        print("1) 繳交作業（自動紀錄時間）")
        print("2) 查看繳交紀錄")
        print("0) 離開")
        cmd = input("選擇：").strip()

        if cmd == "1":
            name = input("姓名：").strip()
            class_name = input("班級：").strip()
            assignment = input("作業名稱/代號（例如 HW1）：").strip()
            print("提交結果：", submit_homework(name, class_name, assignment))

        elif cmd == "2":
            assignment = input("要篩選作業代號（直接 Enter = 全部）：").strip()
            assignment = assignment if assignment else None
            rows = list_submissions(assignment)
            print("\n--- 繳交紀錄 ---")
            for r in rows:
                print(f"{r['submitted_at']} | {r['class']} | {r['student_name']} | {r['assignment']} | {r['id']}")

        elif cmd == "0":
            break
        else:
            print("指令錯誤，請重選。")

if __name__ == "__main__":
    main()
