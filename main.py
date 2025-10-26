import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, UnidentifiedImageError, ImageDraw, ImageFont
from customtkinter import CTkTabview


class MyApp():
    def __init__(self):
        self.original_image = None
        self.image_frame = None
        self.image = None
        self.image_label = None
        self.watermark_text = "Your text"
        self.watermark_size = 50
        self.watermark_opacity = 100
        self.watermark_rotation = 0
        self.watermark_position = None  # Will be set to center by default
        self.dragging = False
        self.drag_start_x = 0
        self.drag_start_y = 0

        ctk.set_appearance_mode("dark")
        self.app = ctk.CTk()
        self.app.title("Watermark App")
        self.app.geometry("1000x600")
        self.app.minsize(800, 500)
        self.button = ctk.CTkButton(
            self.app,
            corner_radius=45,
            text='Open File',
            fg_color='blue',
            command=self.open_file
        )
        self.button.pack(padx=20, pady=250, expand=True)

    def run(self):
        self.app.mainloop()

    def open_file(self):
        file = filedialog.askopenfilename(
            filetypes=[("Image files", "*.png;*.jpg;*.jpeg")]
        )

        if file:
            try:
                self.image = Image.open(file)
                self.original_image = self.image.copy()  # Keep original
            except (UnidentifiedImageError, OSError):
                messagebox.showerror("Invalid File", "Selected file is not a valid image!")
                return

            # Disappear open file button
            self.button.pack_forget()

            # Resize image for display
            self.image.thumbnail((600, 600), Image.Resampling.LANCZOS)
            self.original_image = self.image.copy()  # Update original after resize

            # Create image frame
            self.image_frame = ctk.CTkFrame(self.app, width=600, height=600)
            self.image_frame.pack(padx=5, pady=5, side='right', expand=True, fill='both')

            ctk.CTkLabel(
                self.image_frame,
                text="Image Preview (Live) - Drag to Move Watermark",
                font=('Arial', 14, 'bold')
            ).pack(padx=5, pady=5)

            # Display image with initial watermark
            self.update_watermark_preview()

            # Bind mouse events for dragging watermark
            self.image_label.bind("<Button-1>", self.on_mouse_down)
            self.image_label.bind("<B1-Motion>", self.on_mouse_drag)
            self.image_label.bind("<ButtonRelease-1>", self.on_mouse_up)

            # Create sidebar
            self.sidebar()

    def update_watermark_preview(self):
        """Update the displayed image with watermark in real-time"""
        # Create a fresh copy from original
        preview_image = self.original_image.copy()

        # Apply watermark
        preview_image = self.add_watermark_to_image(preview_image)

        # Create CTkImage
        display_image = ctk.CTkImage(
            light_image=preview_image,
            dark_image=preview_image,
            size=preview_image.size
        )

        # If label doesn't exist, create it
        if self.image_label is None:
            self.image_label = ctk.CTkLabel(
                self.image_frame,
                text='',
                image=display_image
            )
            self.image_label.pack(padx=5, pady=5, expand=True)
        else:
            # Just update the image, don't recreate the label
            self.image_label.configure(image=display_image)
            # Keep reference to prevent garbage collection
            self.image_label.image = display_image

    def add_watermark_to_image(self, img):
        """Add watermark to image with current settings"""
        # Create a transparent overlay
        txt_layer = Image.new('RGBA', img.size, (255, 255, 255, 0))
        draw = ImageDraw.Draw(txt_layer)

        # Try to use a font, fallback to default if not available
        try:
            font = ImageFont.truetype("arial.ttf", self.watermark_size)
        except:
            try:
                # Try other common font names
                font = ImageFont.truetype("Arial.ttf", self.watermark_size)
            except:
                # Use default font (limited size)
                font = ImageFont.load_default()

        # Calculate text dimensions
        bbox = draw.textbbox((0, 0), self.watermark_text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Set position (center by default, or use custom position)
        if self.watermark_position is None:
            position = (
                (img.width - text_width) // 2,
                (img.height - text_height) // 2
            )
        else:
            position = self.watermark_position

        # Calculate opacity (0-255)
        opacity = int(255 * (self.watermark_opacity / 100))

        # Draw text
        draw.text(
            position,
            self.watermark_text,
            fill=(255, 255, 255, opacity),
            font=font
        )

        # Rotate the text layer if needed
        if self.watermark_rotation != 0:
            txt_layer = txt_layer.rotate(self.watermark_rotation, expand=False)

        # Composite the text layer onto the image
        if img.mode != 'RGBA':
            img = img.convert('RGBA')

        result = Image.alpha_composite(img, txt_layer)

        # Convert back to RGB for display
        return result.convert('RGB')

    def sidebar(self):
        # Sidebar frame
        tools_frame = ctk.CTkFrame(self.app, width=390)
        tools_frame.pack(padx=10, pady=5, side='left', fill='y')

        # TabView inside the sidebar
        self.tabs = ctk.CTkTabview(tools_frame)
        self.tabs.pack(expand=True, fill='both', padx=10, pady=10)

        # Create tabs
        self.tabs.add("Add Text")
        self.tabs.add("Add Image")

        # Call method to add widgets into Add Text tab
        self.add_text_tab()

    def add_text_tab(self):
        # Get the tab frame object correctly
        text_tab = self.tabs.tab("Add Text")

        # Text Entry Frame
        tab_frame = ctk.CTkFrame(
            master=text_tab,
            width=350,
            height=50,
            fg_color="grey",
            corner_radius=10
        )
        tab_frame.grid(row=0, column=0, padx=20, pady=10, sticky='ew')

        label = ctk.CTkLabel(master=tab_frame, text="Enter text:")
        label.grid(row=0, column=0, padx=20, pady=10, sticky="w")

        self.entry = ctk.CTkEntry(master=tab_frame, placeholder_text="Your Text")
        self.entry.grid(row=0, column=1, padx=10, pady=10, sticky="we")
        self.entry.bind("<KeyRelease>", self.on_text_change)

        # Size Frame
        slider_frame = ctk.CTkFrame(
            master=text_tab,
            width=350,
            height=50,
            fg_color="grey",
            corner_radius=10
        )
        slider_frame.grid(row=1, column=0, padx=20, pady=10, sticky='ew')

        slider_text_label = ctk.CTkLabel(
            master=slider_frame,
            text='Size',
            width=60,
            height=20
        )
        slider_text_label.grid(row=0, column=0, padx=5, pady=10)

        self.size_slider = ctk.CTkSlider(
            master=slider_frame,
            from_=10,
            to=200,
            command=self.on_size_change
        )
        self.size_slider.grid(row=0, column=1, padx=5, pady=10)
        self.size_slider.set(50)

        self.slider_label = ctk.CTkLabel(
            master=slider_frame,
            text='50',
            width=40,
            height=20
        )
        self.slider_label.grid(row=0, column=2, padx=5, pady=10)

        # Opacity Frame
        opacity_frame = ctk.CTkFrame(
            master=text_tab,
            width=350,
            height=50,
            fg_color="grey",
            corner_radius=10
        )
        opacity_frame.grid(row=2, column=0, padx=20, pady=10, sticky='ew')

        slider_opa_text_label = ctk.CTkLabel(
            master=opacity_frame,
            text='Opacity',
            width=60,
            height=20
        )
        slider_opa_text_label.grid(row=0, column=0, padx=5, pady=10)

        self.opacity_slider = ctk.CTkSlider(
            master=opacity_frame,
            from_=0,
            to=100,
            command=self.on_opacity_change
        )
        self.opacity_slider.grid(row=0, column=1, padx=5, pady=10)
        self.opacity_slider.set(100)

        self.slider_opa_label = ctk.CTkLabel(
            master=opacity_frame,
            text='100%',
            width=40,
            height=20
        )
        self.slider_opa_label.grid(row=0, column=2, padx=5, pady=10)

        # Rotation Frame
        rotation_frame = ctk.CTkFrame(
            master=text_tab,
            width=350,
            height=50,
            fg_color="grey",
            corner_radius=10
        )
        rotation_frame.grid(row=3, column=0, padx=20, pady=10, sticky='ew')

        slider_rot_text_label = ctk.CTkLabel(
            master=rotation_frame,
            text='Rotation',
            width=60,
            height=20
        )
        slider_rot_text_label.grid(row=0, column=0, padx=5, pady=10)

        self.rotation_slider = ctk.CTkSlider(
            master=rotation_frame,
            from_=-180,
            to=180,
            command=self.on_rotation_change
        )
        self.rotation_slider.grid(row=0, column=1, padx=5, pady=10)
        self.rotation_slider.set(0)

        self.slider_rot_label = ctk.CTkLabel(
            master=rotation_frame,
            text='0°',
            width=40,
            height=20
        )
        self.slider_rot_label.grid(row=0, column=2, padx=5, pady=10)

        # Save Button
        save_btn = ctk.CTkButton(
            master=text_tab,
            text="Save Image",
            command=self.save_image,
            fg_color="green"
        )
        save_btn.grid(row=4, column=0, padx=20, pady=20, sticky='ew')

    def on_text_change(self, event):
        text = self.entry.get()
        self.watermark_text = text if text else "Your text"
        self.update_watermark_preview()

    def on_size_change(self, value):
        self.watermark_size = int(value)
        self.slider_label.configure(text=f"{int(value)}")
        self.update_watermark_preview()

    def on_opacity_change(self, value):
        self.watermark_opacity = int(value)
        self.slider_opa_label.configure(text=f"{int(value)}%")
        self.update_watermark_preview()

    def on_rotation_change(self, value):
        self.watermark_rotation = int(value)
        self.slider_rot_label.configure(text=f"{int(value)}°")
        self.update_watermark_preview()

    def on_mouse_down(self, event):
        """Start dragging the watermark"""
        self.dragging = True
        self.drag_start_x = event.x
        self.drag_start_y = event.y

    def on_mouse_drag(self, event):
        """Drag the watermark to new position"""
        if self.dragging:
            # Calculate the delta movement
            dx = event.x - self.drag_start_x
            dy = event.y - self.drag_start_y

            # Update position
            if self.watermark_position is None:
                # Initialize from center
                from PIL import ImageDraw, ImageFont
                try:
                    font = ImageFont.truetype("arial.ttf", self.watermark_size)
                except:
                    try:
                        font = ImageFont.truetype("Arial.ttf", self.watermark_size)
                    except:
                        font = ImageFont.load_default()

                temp_img = Image.new('RGBA', self.original_image.size, (0, 0, 0, 0))
                temp_draw = ImageDraw.Draw(temp_img)
                bbox = temp_draw.textbbox((0, 0), self.watermark_text, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]

                self.watermark_position = [
                    (self.original_image.width - text_width) // 2,
                    (self.original_image.height - text_height) // 2
                ]

            # Update position with delta
            self.watermark_position[0] += dx
            self.watermark_position[1] += dy

            # Update drag start for next movement
            self.drag_start_x = event.x
            self.drag_start_y = event.y

            # Update preview
            self.update_watermark_preview()

    def on_mouse_up(self, event):
        """Stop dragging"""
        self.dragging = False

    def save_image(self):
        """Save the watermarked image"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".png",
            filetypes=[
                ("PNG files", "*.png"),
                ("JPEG files", "*.jpg"),
                ("All files", "*.*")
            ]
        )

        if file_path:
            # Create final watermarked image
            final_image = self.original_image.copy()
            final_image = self.add_watermark_to_image(final_image)

            # Save
            final_image.save(file_path)
            messagebox.showinfo("Success", f"Image saved to:\n{file_path}")


if __name__ == "__main__":
    app = MyApp()
    app.run()