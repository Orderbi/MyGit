import tkinter as tk
#数学
root = tk.Tk()
root.title("订单系统")
root.geometry("500x500-10-10")
root.resizable(True,True)

# 顶部工具栏Frame
toolbar = tk.Frame(root, bg="red", height=40)
toolbar.pack(fill="x")  # 横向填充


# 3.1 按钮（Button）——点击触发事件
# def click():
#     print("你点击了一个按钮")
#
#
# btn = tk.Button(toolbar, text="按钮", command=click)
# btn.pack(side='right', fill='y')

# 3.2文本标签（Label）——展示信息
label = tk.Label(
    root,
    text="示例标签",
    font=("微软雅黑", 14),
    fg="blue",
    bg="lightyellow",
    width=30,
    height=2,
    anchor="center",
    relief="ridge",
    borderwidth=2,
    padx=10,
    pady=10,
    cursor="heart"
)
label.pack()

# 3.3 输入框（Entry）——获取用户输入
# ent = tk.Entry(toolbar)
# ent.pack()
#
# def entry():
#     print("你输入的内容是: %s" % ent.get())
#
#
# btn1 = tk.Button(toolbar, text="提交", command=entry)
# btn1.pack()
#
# #3.4 文本框（Text）——多行输入
# text=tk.Text(toolbar,height=10,width=10)
# text.pack()
root.mainloop()
