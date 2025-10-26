from tkinter import Tk, Canvas, Label, Button, Entry, filedialog, messagebox
from turtle import width
from PIL import Image, ImageTk, ImageDraw, ImageFont

# ---------------------------- CONSTANTS ------------------------------- #
GREY = "#535353"
FONT_NAME = "Courier"

uploaded_img = None
image_pil = None
text_id = None

start_x, start_y = 0, 0


# ---------------------------- Watermaking Mechanism ---------------- --------------- #
def upload_img():
    """Upload Image via Pillow - Convert it to Tkinter PhotoImage"""
    global uploaded_img, image_pil

    file_path = filedialog.askopenfilename(
        initialdir="/",
        title="Select an image file",
        filetypes=(("Image files", "*.jpg *.jpeg *.png *.gif"), ("All files", "*.*")),
    )

    if file_path:
        try:
            # Open the image using Pillow
            image_pil = Image.open(file_path)
            image_pil.thumbnail((400, 400))  # Resize to fit canvas

            # Convert the Pillow image to a Tkinter PhotoImage
            uploaded_img = ImageTk.PhotoImage(image_pil)

            # Update the Canvas with the new image
            canvas.create_image(0, 0, anchor="nw", image=uploaded_img)

            upload_btn.grid_forget()
            watermark_btn.grid(row=3, column=0)

        except Exception as e:
            messagebox.showwarning("Error", f"Error loading image: {e}")


def add_watermark():
    """Show entry box for watermark input"""
    global image_pil
    if image_pil is None:
        messagebox.showwarning("No Image", "Please upload an image first.")
        return

    # Show Watermark btn
    watermark_entry.grid(row=2, column=0, pady=5)
    watermark_entry.focus_set()  # user can start typing instantly

    # Hide watermark button, show save
    watermark_btn.grid_forget()
    watermark_move_btn.grid(row=3, column=0)


def place_watermark():
    """Draw watermark text in center of canvas"""
    global text_id
    watermark_text = watermark_entry.get()

    if not watermark_text:
        messagebox.showwarning(
            "Missing Watermark", "Please enter watermark text before adding."
        )
        return

    # Get canvas size
    canvas_width, canvas_height = canvas.winfo_width(), canvas.winfo_height()

    # Draw text in center
    text_id = canvas.create_text(
        canvas_width / 2,
        canvas_height / 2,
        text=watermark_text,
        fill="white",
        font=("Arial", 24, "bold"),
    )

    # Allow text drag
    canvas.tag_bind(text_id, "<Button-1>", start_move)
    canvas.tag_bind(text_id, "<B1-Motion>", do_move)

    # Replace save button with "Finalize" (optional later)
    messagebox.showinfo("Watermark Added", "You can drag the watermark to move it.")
    save_btn.grid(row=4, column=0)


def start_move(event):
    global start_x, start_y
    start_x, start_y = event.x, event.y


def do_move(event):
    global start_x, start_y
    x, y = event.x - start_x, event.y - start_y
    canvas.move(text_id, x, y)
    start_x, start_y = event.x, event.y


def get_watermark_details():
    """Return text and position from canvas for watermark"""
    if text_id is None:
        return None, None
    text = canvas.itemcget(text_id, "text")
    x, y = canvas.coords(text_id)
    return text, (x, y)


def save_img():
    global image_pil, uploaded_img, text_id

    if image_pil is None:
        messagebox.showwarning("No Image", "Please upload an image first.")
        return

    if text_id is None:
        messagebox.showwarning("No Watermark", "Please add watermark first.")
        return

    text, position = get_watermark_details()
    if not text:
        messagebox.showwarning("Missing", "No watermark text found.")
        return

    if not position:
        messagebox.showwarning("Missing", "Watermark position not found.")
        return

    # Make a copy (so the original stays clean)
    image_copy = image_pil.copy()
    draw = ImageDraw.Draw(image_copy)

    # Draw the watermark text onto the copied image
    font = ImageFont.truetype("arial.ttf", 24)
    draw.text(position, text, fill=(255, 255, 255, 128), font=font)

    # Save Image directory
    save_path = filedialog.asksaveasfilename(
        defaultextension=".png",
        filetypes=[
            ("PNG Files", "*.png"),
            ("JPEG Files", "*.jpg"),
            ("All Files", "*.*"),
        ],
    )

    # placeholder — After saving
    if save_path:
        image_copy.save(save_path)
        messagebox.showinfo("Done", "Image saved — you can upload another if you wish.")

        # Reset app state
        canvas.delete("all")
        image_pil = None
        uploaded_img = None
        text_id = None
        save_btn.grid_forget()
        watermark_entry.grid_forget()
        watermark_move_btn.grid_forget()
        upload_btn.grid(row=1, column=0)


# ---------------------------- App UI Setup ---------------- --------------- #
window = Tk()
window.title("Watermark Demo")
window.config(padx=10, pady=5, bg=GREY)

# Image Canvas
canvas = Canvas(window, width=400, height=400, bg=GREY, highlightthickness=0)
canvas.grid(row=0, column=0)

# Upload btn
upload_btn = Button(text="Upload Image", command=upload_img)
upload_btn.grid(row=1, column=0)

# Watermark entry
watermark_entry = Entry(window, width=30)
watermark_entry.grid_forget()

# Add watermark btn
watermark_btn = Button(text="Add Watermark", command=add_watermark)
watermark_btn.grid_forget()

# Move watermark btn
watermark_move_btn = Button(text="Create Watermark", command=place_watermark)
watermark_move_btn.grid_forget()

# Save btn
save_btn = Button(text="Save Image", command=save_img)
save_btn.grid_forget()

window.mainloop()


