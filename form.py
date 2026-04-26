import tkinter as tk 

def submit():
    name = entry_name.get()
    age = entry_age.get()
    label_result.config(text=f"Hello {name},you are {age} years old!")
root = tk.Tk()
tk.Label(root,text = "name").pack()
entry_name = tk.Entry(root)
entry_name.pack()

tk.Label(root,text = "age").pack()
entry_age = tk.Entry(root)
entry_age.pack()

tk.Label(root,text = "Label_rseult").pack()
label_result = tk.Label()
label_result.pack()

tk.Button(root,text="Submit",command = submit).pack()
result = tk.Label(root,text="")
result.pack()
root.mainloop()