import tkinter as tk
from tkinter import ttk, simpledialog, messagebox
import json
from db import db_session

def get_pending_mappings(db_path='claims.db'):
    with db_session(db_path) as conn:
        cur = conn.cursor()
        cur.execute('''
            SELECT m.id, e.filename, e.provider, e.columns, m.mapping_json
            FROM mappings m
            JOIN envelopes e ON m.envelope_id = e.id
            WHERE m.confirmed = 0
        ''')
        return cur.fetchall()

def confirm_mapping(mapping_id, new_mapping, reviewer, db_path='claims.db'):
    with db_session(db_path) as conn:
        cur = conn.cursor()
        cur.execute("UPDATE mappings SET mapping_json=?, confirmed=1, reviewed_by=?, reviewed_at=CURRENT_TIMESTAMP WHERE id=?", (json.dumps(new_mapping), reviewer, mapping_id))
        cur.execute("UPDATE envelopes SET mapping_confirmed=1 WHERE id=(SELECT envelope_id FROM mappings WHERE id=?)", (mapping_id,))

class MappingReviewApp:
    def __init__(self, root):
        self.root = root
        self.refresh_table()

    def refresh_table(self):
        for widget in self.root.winfo_children():
            widget.destroy()
        data = get_pending_mappings()
        if not data:
            tk.Label(self.root, text="No pending mappings!").pack()
            return
        for mapping_id, filename, provider, columns, mapping_json in data:
            frame = ttk.LabelFrame(self.root, text=f'{filename} ({provider})')
            frame.pack(fill='x', padx=10, pady=5)
            orig_cols = columns.split(',')
            mapping = json.loads(mapping_json)
            entries = {}
            for c in orig_cols:
                row = ttk.Frame(frame)
                row.pack(fill='x')
                tk.Label(row, text=c).pack(side='left')
                ent = tk.Entry(row)
                ent.insert(0, mapping.get(c, ''))
                ent.pack(fill='x', expand=1, side='left')
                entries[c] = ent
            def on_confirm(mid=mapping_id, entries=entries):
                new_map = {c: entries[c].get() for c in orig_cols}
                reviewer = simpledialog.askstring('Reviewer Name','Enter your name:')
                confirm_mapping(mid, new_map, reviewer)
                messagebox.showinfo('Success', 'Mapping confirmed')
                self.refresh_table()
            btn = tk.Button(frame, text='Confirm', command=on_confirm)
            btn.pack(pady=5)

def main():
    root = tk.Tk()
    root.title('Claims Schema Mapping Review')
    app = MappingReviewApp(root)
    root.mainloop()

if __name__ == '__main__':
    main()
