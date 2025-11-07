
"""
图像编辑器 v3.0
功能改进：
1. 修复继承方法可见性问题
2. 添加操作撤销栈（支持10步撤销）
3. 所有按钮添加功能提示
4. 优化水印去除交互流程
"""
import tkinter as tk
from tkinter import filedialog, ttk
from PIL import Image, ImageTk, ImageDraw
import cv2
import numpy as np

class ToolTip:
    """按钮悬浮提示组件"""
    def __init__(self, widget, text):
        self.widget = widget
        self.text = text
        self.tip_window = None
        widget.bind("<Enter>", self.show_tip)
        widget.bind("<Leave>", self.hide_tip)

    def show_tip(self, _=None):
        """显示提示框"""
        x = self.widget.winfo_rootx() + 25
        y = self.widget.winfo_rooty() + 25
        self.tip_window = tk.Toplevel(self.widget)
        self.tip_window.wm_overrideredirect(True)
        self.tip_window.wm_geometry(f"+{x}+{y}")
        label = tk.Label(
            self.tip_window, text=self.text,
            bg="#ffffe0", relief=tk.SOLID,
            borderwidth=1, padx=2, pady=2
        )
        label.pack()

    def hide_tip(self, _=None):
        """隐藏提示框"""
        if self.tip_window:
            self.tip_window.destroy()

class ImageEditor:
    """图像编辑器基类"""
    def __init__(self, root):
        self.root = root
        self.root.title("图像编辑器 v3.0")
        self.current_image = None
        self.original_image = None
        self.display_width = 800
        self.display_height = 600
        self.history_stack = []
        self.max_history = 10

        self._create_ui()
        self._setup_bindings()

    def _create_ui(self):
        """创建用户界面"""
        # 主画布
        self.canvas = tk.Canvas(
            self.root,
            width=self.display_width,
            height=self.display_height,
            bg='#2d2d2d'
        )
        self.canvas.pack(expand=True, fill=tk.BOTH)

        # 状态栏
        self.status_var = tk.StringVar()
        self.status_bar = ttk.Label(
            self.root,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        self.status_bar.pack(fill=tk.X)

        # 工具栏
        self.toolbar = tk.Frame(self.root, bg='#3d3d3d')
        self.toolbar.pack(fill=tk.X)

        # 基础功能按钮
        self._add_button("打开图片", self.open_image, "打开图像文件")
        self._add_button("保存图片", self.save_image, "保存当前图像")
        self._add_button("撤销操作", self.undo, "撤销上一步操作")

    def _add_button(self, text, command, tooltip):
        """添加带提示的按钮"""
        btn = tk.Button(self.toolbar, text=text, command=command)
        btn.pack(side=tk.LEFT, padx=2)
        ToolTip(btn, tooltip)

    def _update_status(self, message):
        """更新状态栏"""
        self.status_var.set(message)
        self.root.after(3000, lambda: self.status_var.set("就绪"))

    def _add_to_history(self):
        """记录操作历史"""
        if self.current_image and len(self.history_stack) < self.max_history:
            self.history_stack.append(self.current_image.copy())

    def open_image(self):
        """打开图像文件"""
        file_path = filedialog.askopenfilename(
            filetypes=[("图片文件", "*.jpg *.jpeg *.png *.bmp")]
        )
        if file_path:
            self.original_image = Image.open(file_path)
            self.current_image = self.original_image.copy()
            self._display_image()
            self._update_status(f"已加载: {file_path}")

    def save_image(self):
        """保存图像文件"""
        if self.current_image:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                filetypes=[("PNG文件", "*.png"), ("JPEG文件", "*.jpg")]
            )
            if file_path:
                self.current_image.save(file_path)
                self._update_status(f"已保存: {file_path}")

    def undo(self):
        """撤销操作"""
        if self.history_stack:
            self.current_image = self.history_stack.pop()
            self._display_image()
            self._update_status("已撤销上一步操作")

    def _display_image(self):
        """显示当前图像"""
        if self.current_image:
            img = self._resize_to_canvas(self.current_image)
            self.tk_image = ImageTk.PhotoImage(img)
            self.canvas.delete("all")
            self.canvas.create_image(
                self.display_width//2,
                self.display_height//2,
                image=self.tk_image,
                anchor=tk.CENTER
            )

    def _resize_to_canvas(self, image):
        """调整图像尺寸"""
        ratio = min(
            self.display_width / image.width,
            self.display_height / image.height
        )
        new_size = (int(image.width * ratio), int(image.height * ratio))
        return image.resize(new_size, Image.LANCZOS)

    def _setup_bindings(self):
        """事件绑定"""
        self.root.bind("<Configure>", self._on_resize)

    def _on_resize(self, event):
        """窗口缩放事件"""
        if event.widget == self.root:
            self.display_width = event.width
            self.display_height = event.height - self.toolbar.winfo_height()
            if hasattr(self, 'current_image') and self.current_image:
                self._display_image()

class WatermarkRemover:
    """水印处理器"""
    def __init__(self, image):
        self.image = image
        self.mask = None

    def auto_remove(self, threshold=200):
        """自动去水印"""
        gray = cv2.cvtColor(np.array(self.image), cv2.COLOR_RGB2GRAY)
        _, mask = cv2.threshold(gray, threshold, 255, cv2.THRESH_BINARY_INV)
        self.mask = Image.fromarray(mask)
        return self._inpaint()

    def manual_remove(self, coordinates):
        """手动去水印"""
        mask = Image.new('L', self.image.size, 0)
        draw = ImageDraw.Draw(mask)
        for coord in coordinates:
            draw.rectangle(coord, fill=255)
        self.mask = mask
        return self._inpaint()

    def _inpaint(self):
        """执行修复算法"""
        img_np = np.array(self.image.convert('RGB'))
        mask_np = np.array(self.mask)
        result = cv2.inpaint(img_np, mask_np, 3, cv2.INPAINT_TELEA)
        return Image.fromarray(result)

class EnhancedImageEditor(ImageEditor):
    """增强版编辑器"""
    def __init__(self, root):
        super().__init__(root)
        self.selection_coords = []
        self.selection_rect = None
        self._add_watermark_tools()

    def _add_watermark_tools(self):
        """添加水印工具"""
        wm_frame = tk.Frame(self.toolbar)

        self._add_wm_button(wm_frame, "智能去水印", self._auto_remove,
                          "自动检测并去除浅色水印")
        self._add_wm_button(wm_frame, "手动选择", self._start_select,
                          "框选需要去除的水印区域")
        self._add_wm_button(wm_frame, "执行去除", self._apply_remove,
                          "去除已选中的水印区域")
        self._add_wm_button(wm_frame, "取消选择", self._cancel_select,
                          "取消当前选区")

        wm_frame.pack(side=tk.LEFT, padx=10)

    def _add_wm_button(self, frame, text, command, tip):
        """添加水印工具按钮"""
        btn = tk.Button(frame, text=text, command=command)
        btn.pack(side=tk.LEFT, padx=2)
        ToolTip(btn, tip)

    def _auto_remove(self):
        """智能去水印"""
        if self.current_image:
            self._add_to_history()
            remover = WatermarkRemover(self.current_image)
            self.current_image = remover.auto_remove()
            self._display_image()
            self._update_status("智能去水印完成")

    def _start_select(self):
        """开始手动选择"""
        if self.current_image:
            self.selection_mode = True
            self.canvas.bind("<Button-1>", self._on_select_start)
            self.canvas.bind("<B1-Motion>", self._on_select_drag)
            self.canvas.bind("<ButtonRelease-1>", self._on_select_end)
            self._update_status("请框选水印区域")

    def _on_select_start(self, event):
        """开始框选"""
        self.selection_start = (event.x, event.y)
        self.selection_rect = self.canvas.create_rectangle(
            *self.selection_start, *self.selection_start,
            outline='red', width=2, dash=(4,2)
        )

    def _on_select_drag(self, event):
        """拖动框选"""
        self.canvas.coords(
            self.selection_rect,
            *self.selection_start, event.x, event.y
        )

    def _on_select_end(self, event):
        """结束框选"""
        x1, y1 = self.selection_start
        x2, y2 = event.x, event.y
        self.selection_coords.append((
            min(x1,x2), min(y1,y2),
            max(x1,x2), max(y1,y2)
        ))

    def _apply_remove(self):
        """应用水印去除"""
        if self.current_image and self.selection_coords:
            self._add_to_history()
            img_w, img_h = self.current_image.size
            canvas_w = self.canvas.winfo_width()
            canvas_h = self.canvas.winfo_height()

            ratio = min(canvas_w/img_w, canvas_h/img_h)
            real_coords = []

            for x1,y1,x2,y2 in self.selection_coords:
                real_coords.append((
                    int(x1/ratio), int(y1/ratio),
                    int(x2/ratio), int(y2/ratio)
                ))

            remover = WatermarkRemover(self.current_image)
            self.current_image = remover.manual_remove(real_coords)
            self._display_image()
            self._update_status(f"已去除 {len(real_coords)} 处水印")
            self._cancel_select()

    def _cancel_select(self):
        """取消选择"""
        self.selection_mode = False
        self.selection_coords = []
        if self.selection_rect:
            self.canvas.delete(self.selection_rect)
        self.canvas.unbind("<Button-1>")
        self.canvas.unbind("<B1-Motion>")
        self.canvas.unbind("<ButtonRelease-1>")
        self._update_status("已取消选择")

if __name__ == "__main__":
    root = tk.Tk()
    app = EnhancedImageEditor(root)
    root.mainloop()
