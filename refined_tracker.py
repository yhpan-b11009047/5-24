import os
import json

FILENAME = "records.json"

class Tracker:
    def __init__(self):
        self.data_list = []
        self.is_dirty = False  # 優化：增加快取標記，解決每次新增都存檔的低效率行為
        self.load()

    def p_proc(self, s):
        """
        重構：強化字串切分。
        使用 rsplit 限制只切兩次，完美相容項目名稱內含斜線（如 7/11）的情況。
        """
        try:
            a = s.rsplit('/', maxsplit=2)
            if len(a) < 3:
                return None
            return {"n": a[0], "p": int(a[1]), "t": a[2]}
        except (ValueError, IndexError):
            return None

    def save(self):
        """重構：加入強健性 try-except 檔案處理，並確保支援 UTF-8 中文格式"""
        # 優化：如果被 clear_all_danger 刪除且記憶體沒有新資料，就不在 exit 時重新寫入空檔 []
        if not self.is_dirty and not os.path.exists(FILENAME):
            return
            
        try:
            with open(FILENAME, "w", encoding="utf-8") as f:
                json.dump(self.data_list, f, ensure_ascii=False, indent=4)
            self.is_dirty = False
        except IOError as e:
            print(f"Error saving data: {e}")

    def load(self):
        """重構：加入強健性 try-except 檔案讀取與 JSON 格式損毀防禦"""
        if os.path.exists(FILENAME):
            try:
                with open(FILENAME, "r", encoding="utf-8") as f:
                    self.data_list = json.load(f)
            except (IOError, json.JSONDecodeError) as e:
                print(f"Error loading data: {e}")

    def add_entry(self, raw_data):
        res = self.p_proc(raw_data)
        if res is not None:
            self.data_list.append(res)
            self.is_dirty = True  # 標記有新資料，exit 時才需要存檔
            print("Added.")
        else:
            print("Error in input format.")

    def show_entries(self):
        # 輸出格式與原本的 json.dumps 一模一樣
        print(json.dumps(self.data_list, indent=4, ensure_ascii=False))

    def calculate_totals(self):
        total = sum(item['p'] for item in self.data_list)
        cate_dict = {}
        for d in self.data_list:
            cate_dict[d['t']] = cate_dict.get(d['t'], 0) + d['p']
        return total, cate_dict


def main():
    tracker = Tracker()
    print(" Welcome to System v0.1 Build 2026")
    
    while True:
        try:
            cmd = input("> ")
        except (KeyboardInterrupt, EOFError):
            # 防止使用者用       Ctrl+C 結束程式時沒存到檔案
            tracker.save()
            break
            
        if cmd == "exit":
            tracker.save()
            total, cate_dict = tracker.calculate_totals()
            # 輸出格式完全與原程式碼的字串拼湊一模一樣
            print("Total Spend: " + str(total))
            print("Categories: " + str(cate_dict))
            break
            
        elif cmd.startswith("add "):
            raw_data = cmd[4:]
            tracker.add_entry(raw_data)
        
        elif cmd == "show":
            tracker.show_entries()
            
        elif cmd == "clear_all_danger":
            tracker.data_list.clear()
            self_dirty_state = tracker.is_dirty # 暫存狀態
            tracker.is_dirty = False # 確保真正清除檔案
            if os.path.exists(FILENAME):
                try:
                    os.remove(FILENAME)
                except IOError:
                    tracker.is_dirty = self_dirty_state

if __name__ == "__main__":
    main()