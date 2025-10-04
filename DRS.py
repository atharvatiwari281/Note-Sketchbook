"""
Simple Graphical App using only Python built-in modules (tkinter)
Features:
 - Text editor with New / Open / Save / Save As
 - Basic text formatting (font size toggle)
 - Color picker for text
 - Simple drawing canvas (draw with mouse, clear, save as PostScript)
 - Search within text
 - Status bar showing cursor position
 - About dialog

Run: python tk_graphical_app.py

This is a single-file app that uses only Python's standard library.
"""

import tkinter as tk
from tkinter import ttk
from tkinter import filedialog, messagebox, colorchooser, simpledialog
import os
import sys
import time

APP_TITLE = "PyBuilt GUI — Notes & Sketch"

class TextEditor(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self.master = master
        self.filepath = None
        self._create_widgets()
        self._bind_events()

    def _create_widgets(self):
        # Toolbar
        toolbar = tk.Frame(self, bd=1, relief=tk.RAISED)
        toolbar.pack(side=tk.TOP, fill=tk.X)

        new_btn = ttk.Button(toolbar, text='New', command=self.new_file)
        open_btn = ttk.Button(toolbar, text='Open', command=self.open_file)
        save_btn = ttk.Button(toolbar, text='Save', command=self.save_file)
        saveas_btn = ttk.Button(toolbar, text='Save As', command=self.save_as)
        search_btn = ttk.Button(toolbar, text='Find', command=self.find_text)
        color_btn = ttk.Button(toolbar, text='Text Color', command=self.choose_color)
        bigger_btn = ttk.Button(toolbar, text='A+', command=lambda:self.change_font(2))
        smaller_btn = ttk.Button(toolbar, text='A-', command=lambda:self.change_font(-2))

        for w in (new_btn, open_btn, save_btn, saveas_btn, search_btn, color_btn, bigger_btn, smaller_btn):
            w.pack(side=tk.LEFT, padx=2, pady=2)

        # Text widget with scrollbar
        text_frame = tk.Frame(self)
        text_frame.pack(fill=tk.BOTH, expand=True)

        self.text = tk.Text(text_frame, wrap=tk.WORD, undo=True)
        self.text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        scrollbar = ttk.Scrollbar(text_frame, orient=tk.VERTICAL, command=self.text.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.text['yscrollcommand'] = scrollbar.set

        # Status bar
        self.status = tk.StringVar()
        self.status.set('Ln 1, Col 1')
        status_bar = tk.Label(self, textvariable=self.status, anchor='w')
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)

        # default font size
        self.font_size = 12
        self.text.configure(font=(None, self.font_size))

    def _bind_events(self):
        self.text.bind('<<Modified>>', self._on_modified)
        self.text.bind('<KeyRelease>', self._update_cursor)
        self.text.bind('<ButtonRelease>', self._update_cursor)

    def _on_modified(self, event=None):
        # Reset modified flag and update status
        self.text.edit_modified(False)
        self._update_cursor()

    def _update_cursor(self, event=None):
        try:
            index = self.text.index(tk.INSERT)
            line, col = index.split('.')
            self.status.set(f'Ln {line}, Col {int(col)+1}')
        except Exception:
            pass

    def new_file(self):
        if self._confirm_unsaved():
            self.text.delete('1.0', tk.END)
            self.filepath = None
            self.master.title(APP_TITLE)

    def open_file(self):
        if not self._confirm_unsaved():
            return
        path = filedialog.askopenfilename(filetypes=[('Text Files', '*.txt'), ('All Files', '*.*')])
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = f.read()
                self.text.delete('1.0', tk.END)
                self.text.insert('1.0', data)
                self.filepath = path
                self.master.title(f"{os.path.basename(path)} - {APP_TITLE}")
            except Exception as e:
                messagebox.showerror('Open Error', str(e))

    def save_file(self):
        if not self.filepath:
            return self.save_as()
        try:
            with open(self.filepath, 'w', encoding='utf-8') as f:
                f.write(self.text.get('1.0', tk.END))
            messagebox.showinfo('Saved', f'Saved to {self.filepath}')
        except Exception as e:
            messagebox.showerror('Save Error', str(e))

    def save_as(self):
        path = filedialog.asksaveasfilename(defaultextension='.txt', filetypes=[('Text Files','*.txt'), ('All Files','*.*')])
        if path:
            self.filepath = path
            self.save_file()
            self.master.title(f"{os.path.basename(path)} - {APP_TITLE}")

    def _confirm_unsaved(self):
        content = self.text.get('1.0', tk.END).strip()
        if content and not self.filepath:
            # If there's text and no saved file, ask
            res = messagebox.askyesnocancel('Unsaved', 'You have unsaved text. Save now?')
            if res is None:
                return False
            if res:
                return self.save_as() is None or True
        return True

    def change_font(self, delta):
        self.font_size = max(8, self.font_size + delta)
        self.text.configure(font=(None, self.font_size))

    def choose_color(self):
        color = colorchooser.askcolor(title='Choose text color')
        if color and color[1]:
            try:
                self.text.tag_add('sel_color', 'sel.first', 'sel.last')
                self.text.tag_configure('sel_color', foreground=color[1])
            except tk.TclError:
                messagebox.showinfo('Select Text', 'Please select some text to color.')

    def find_text(self):
        needle = simpledialog.askstring('Find', 'Enter text to find:')
        if not needle:
            return
        start = '1.0'
        matches = 0
        self.text.tag_remove('found', '1.0', tk.END)
        while True:
            pos = self.text.search(needle, start, stopindex=tk.END)
            if not pos:
                break
            end = f"{pos}+{len(needle)}c"
            self.text.tag_add('found', pos, end)
            start = end
            matches += 1
        if matches:
            self.text.tag_config('found', background='yellow')
            messagebox.showinfo('Found', f'Found {matches} occurrence(s)')
        else:
            messagebox.showinfo('Found', 'No matches')


class SketchPad(tk.Frame):
    def __init__(self, master):
        super().__init__(master)
        self._create_widgets()
        self._bind_events()

    def _create_widgets(self):
        tool_frame = tk.Frame(self)
        tool_frame.pack(side=tk.TOP, fill=tk.X)

        clear_btn = ttk.Button(tool_frame, text='Clear', command=self.clear)
        save_btn = ttk.Button(tool_frame, text='Save PS', command=self.save_ps)
        color_btn = ttk.Button(tool_frame, text='Pen Color', command=self.choose_color)
        size_btn = ttk.Button(tool_frame, text='Pen Size', command=self.choose_size)

        for w in (clear_btn, save_btn, color_btn, size_btn):
            w.pack(side=tk.LEFT, padx=2, pady=2)

        self.canvas = tk.Canvas(self, bg='white')
        self.canvas.pack(fill=tk.BOTH, expand=True)

        self.pen_color = '#000000'
        self.pen_size = 3
        self._last = None

    def _bind_events(self):
        self.canvas.bind('<ButtonPress-1>', self._on_down)
        self.canvas.bind('<B1-Motion>', self._on_move)
        self.canvas.bind('<ButtonRelease-1>', self._on_up)

    def _on_down(self, event):
        self._last = (event.x, event.y)

    def _on_move(self, event):
        if self._last:
            x0, y0 = self._last
            x1, y1 = event.x, event.y
            self.canvas.create_line(x0, y0, x1, y1, fill=self.pen_color, width=self.pen_size, capstyle=tk.ROUND, smooth=True)
            self._last = (x1, y1)

    def _on_up(self, event):
        self._last = None

    def clear(self):
        self.canvas.delete('all')

    def choose_color(self):
        color = colorchooser.askcolor(title='Pick pen color')
        if color and color[1]:
            self.pen_color = color[1]

    def choose_size(self):
        size = simpledialog.askinteger('Pen Size', 'Enter pen size (1-20):', minvalue=1, maxvalue=20)
        if size:
            self.pen_size = size

    def save_ps(self):
        path = filedialog.asksaveasfilename(defaultextension='.ps', filetypes=[('PostScript', '*.ps')])
        if path:
            try:
                # Tkinter Canvas can generate PostScript
                ps = self.canvas.postscript(colormode='color')
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(ps)
                messagebox.showinfo('Saved', f'Canvas saved as PostScript to {path}')
            except Exception as e:
                messagebox.showerror('Save Error', str(e))


class MainApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(APP_TITLE)
        self.geometry('900x600')
        self._create_menu()
        self._create_notebook()

    def _create_menu(self):
        menubar = tk.Menu(self)
        filemenu = tk.Menu(menubar, tearoff=0)
        filemenu.add_command(label='New Note', command=self.new_note)
        filemenu.add_command(label='Open Note', command=self.open_note)
        filemenu.add_separator()
        filemenu.add_command(label='Exit', command=self.quit)
        menubar.add_cascade(label='File', menu=filemenu)

        viewmenu = tk.Menu(menubar, tearoff=0)
        viewmenu.add_command(label='New Sketch Tab', command=self.new_sketch)
        menubar.add_cascade(label='View', menu=viewmenu)

        helpmenu = tk.Menu(menubar, tearoff=0)
        helpmenu.add_command(label='About', command=self._about)
        menubar.add_cascade(label='Help', menu=helpmenu)

        self.config(menu=menubar)

    def _create_notebook(self):
        self.notebook = ttk.Notebook(self)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        # Start with a text editor tab
        self.new_note()

    def new_note(self):
        frame = TextEditor(self)
        self.notebook.add(frame, text='Note')
        self.notebook.select(frame)

    def open_note(self):
        path = filedialog.askopenfilename(filetypes=[('Text Files', '*.txt'), ('All Files', '*.*')])
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    data = f.read()
                frame = TextEditor(self)
                frame.text.delete('1.0', tk.END)
                frame.text.insert('1.0', data)
                frame.filepath = path
                self.notebook.add(frame, text=os.path.basename(path))
                self.notebook.select(frame)
            except Exception as e:
                messagebox.showerror('Open Error', str(e))

    def new_sketch(self):
        frame = SketchPad(self)
        self.notebook.add(frame, text='Sketch')
        self.notebook.select(frame)

    def _about(self):
        messagebox.showinfo('About', f'{APP_TITLE}\nBuilt with Python standard library (tkinter)')


if __name__ == '__main__':
    app = MainApp()
    app.mainloop()
