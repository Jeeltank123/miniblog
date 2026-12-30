"""MiniBlog: create, save and view blog posts with a Tkinter GUI."""
import re
import tkinter as tk
from pathlib import Path
from tkinter import messagebox

POSTS_DIR = Path(__file__).resolve().parent / "posts"


class User:
    def __init__(self, name):
        self.name = name.strip()


class Post:
    def __init__(self, user, title, content):
        self.user = user
        self.title = title.strip()
        self.content = content.strip()

    @property
    def filename(self):
        """username_title.txt, with characters unsafe for filenames replaced."""
        def clean(text):
            return re.sub(r"[^\w-]+", "_", text)
        return f"{clean(self.user.name)}_{clean(self.title)}.txt"

    def is_valid(self):
        return all([self.user.name, self.title, self.content])

    def save(self):
        POSTS_DIR.mkdir(exist_ok=True)
        with open(POSTS_DIR / self.filename, "w", encoding="utf-8") as file:
            file.write(f"Author: {self.user.name}\nTitle: {self.title}\n\n{self.content}\n")


class MiniBlogApp:
    def __init__(self, root):
        self.root = root
        root.title("MiniBlog")

        form = tk.Frame(root, padx=10, pady=10)
        form.grid(row=0, column=0, sticky="n")
        tk.Label(form, text="Your Name").pack(anchor="w")
        self.name_entry = tk.Entry(form, width=45)
        self.name_entry.pack(anchor="w")
        tk.Label(form, text="Post Title").pack(anchor="w")
        self.title_entry = tk.Entry(form, width=45)
        self.title_entry.pack(anchor="w")
        tk.Label(form, text="Content").pack(anchor="w")
        self.content_text = tk.Text(form, width=45, height=12, wrap="word")
        self.content_text.pack()
        tk.Button(form, text="Save Post", command=self.save_post).pack(pady=5)
        tk.Button(form, text="Clear", command=self.clear_form).pack()

        viewer = tk.Frame(root, padx=10, pady=10)
        viewer.grid(row=0, column=1, sticky="n")
        tk.Label(viewer, text="Saved Posts (click to view)").pack(anchor="w")
        self.listbox = tk.Listbox(viewer, width=45, height=7, exportselection=False)
        self.listbox.pack()
        self.listbox.bind("<<ListboxSelect>>", self.view_post)
        tk.Button(viewer, text="Refresh", command=self.load_list).pack(pady=5)
        self.viewer_text = tk.Text(viewer, width=45, height=10, wrap="word", state="disabled")
        self.viewer_text.pack()

        self.load_list()

    def save_post(self):
        post = Post(
            User(self.name_entry.get()),
            self.title_entry.get(),
            self.content_text.get("1.0", "end"),
        )
        if not post.is_valid():
            messagebox.showwarning("Missing data", "Please fill in all fields.")
            return
        if (POSTS_DIR / post.filename).exists() and not messagebox.askyesno(
            "Overwrite?", f"{post.filename} already exists. Replace it?"
        ):
            return
        try:
            post.save()
        except OSError as error:
            messagebox.showerror("Error", f"Could not save the post:\n{error}")
            return
        messagebox.showinfo("Saved", f"Post saved as {post.filename}")
        self.clear_form()
        self.load_list()

    def clear_form(self):
        self.name_entry.delete(0, "end")
        self.title_entry.delete(0, "end")
        self.content_text.delete("1.0", "end")

    def load_list(self):
        self.listbox.delete(0, "end")
        for path in sorted(POSTS_DIR.glob("*.txt")):
            self.listbox.insert("end", path.name)

    def view_post(self, event=None):
        selection = self.listbox.curselection()
        if not selection:
            return
        filename = self.listbox.get(selection[0])
        try:
            with open(POSTS_DIR / filename, "r", encoding="utf-8") as file:
                data = file.read()
        except FileNotFoundError:
            messagebox.showerror("Not found", f"{filename} no longer exists.")
            self.load_list()
            return
        except (OSError, UnicodeDecodeError) as error:
            messagebox.showerror("Error", f"Could not read the file:\n{error}")
            return
        self.viewer_text.config(state="normal")
        self.viewer_text.delete("1.0", "end")
        self.viewer_text.insert("1.0", data)
        self.viewer_text.config(state="disabled")


if __name__ == "__main__":
    window = tk.Tk()
    MiniBlogApp(window)
    window.mainloop()
