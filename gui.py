import customtkinter as ctk
from tkinter import filedialog, messagebox
from PIL import Image, ImageTk, UnidentifiedImageError
from customtkinter import CTkTabview
from watermark import add_text_watermark


class MyApp():
    def __init__(self):
        self.original_image = None
        self.image_frame = None
        self.image = None
        ctk.set_appearance_mode("dark")
        self.app = ctk.CTk()
        self.app.title("Watermark App")
        self.app.geometry("1000x600")
        self.app.minsize(800,500)
        self.button = ctk.CTkButton(self.app,corner_radius=45,text='Open File',fg_color='blue',command=self.open_file)
        self.button.pack(padx=20, pady=250,expand=True)


    def run(self):
        self.app.mainloop()


    def open_file(self):
        file = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg")])

        if file:
            try:
                self.image = Image.open(file)
            except (UnidentifiedImageError, OSError):
                messagebox.showerror("Invalid File", "Selected file is not a valid image!")
                return


            #Disappear open file button
            self.button.pack_forget()

            #Resize image
            self.image.thumbnail((600,600), Image.Resampling.LANCZOS)

            display_image = ctk.CTkImage(light_image=self.image, dark_image=self.image, size=(600, 600))
            self.image_frame = ctk.CTkFrame(self.app, width=600, height=600, bg_color="grey")
            self.image_frame.pack(padx=5, pady=5, side='right',expand=True,fill="both")
            ctk.CTkLabel(
                self.image_frame,
                text="Edited Image",

            ).pack(padx=5, pady=5)
            self.original_image=ctk.CTkLabel(self.image_frame,text='', image=display_image)
            self.original_image.pack(padx=5, pady=5)


            self.sidebar()


    def sidebar(self):
        # Sidebar frame
        tools_frame = ctk.CTkFrame(self.app, width=390, height=400)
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


        #Frame
        tab_frame = ctk.CTkFrame(master=text_tab,width=350,height=50,fg_color="grey",corner_radius=10)
        tab_frame.grid(row=0,column=0,padx=20,pady=10,sticky='ew')

        # Now place your widgets *inside* this tab
        label = ctk.CTkLabel(master=tab_frame, text="Enter text:")
        label.grid(row=0, column=0, padx=20, pady=10, sticky="w")

        self.entry = ctk.CTkEntry(master=tab_frame, placeholder_text="Your Text")
        self.entry.grid(row=0, column=1, padx=10, pady=10, sticky="we")




        #Size Frame
        slider_frame = ctk.CTkFrame(master=text_tab, width=350, height=50, fg_color="grey",corner_radius=10)
        slider_frame.grid(row=1, column=0, padx=20, pady=10, sticky='ew')

        slider = ctk.CTkSlider(master=slider_frame,from_=0,to=100,command=self.slider_label_conf)
        slider.grid(row=0,column=1,padx=5,pady=10)
        slider.configure(number_of_steps=100)

        self.slider_label =ctk.CTkLabel(master=slider_frame,text=f'{slider.get():.0f}%',width=20,height=20)
        self.slider_label.grid(row=0,column=2,padx=5,pady=10)

        slider_text_label = ctk.CTkLabel(master=slider_frame, text='Size',width=20,height=20)
        slider_text_label.grid(row=0,column=0,padx=5,pady=10)

        # Opacity Frame
        opacity_frame = ctk.CTkFrame(master=text_tab, width=350, height=50, fg_color="grey", corner_radius=10)
        opacity_frame.grid(row=2, column=0, padx=20, pady=10, sticky='ew')

        slider_opa = ctk.CTkSlider(master=opacity_frame, from_=0, to=100, command=self.slider_opa_label_conf)
        slider_opa.grid(row=0, column=1, padx=5, pady=10)
        slider_opa.configure(number_of_steps=100)


        self.slider_opa_label =ctk.CTkLabel(master=opacity_frame,text=f'{slider.get():.0f}%',width=20,height=20)
        self.slider_opa_label.grid(row=0,column=2,padx=5,pady=10)

        slider_opa_text_label = ctk.CTkLabel(master=opacity_frame, text='Opacity',width=10,height=20)
        slider_opa_text_label.grid(row=0,column=0,padx=5,pady=10)

        # Rotation Frame
        rotation_frame = ctk.CTkFrame(master=text_tab, width=350, height=50, fg_color="grey", corner_radius=10)
        rotation_frame.grid(row=3, column=0, padx=20, pady=10, sticky='ew')

        slider_rot = ctk.CTkSlider(master=rotation_frame, from_=-180, to=180, command=self.slider_rot_label_conf)
        slider_rot.grid(row=0, column=1, padx=5, pady=10)
        slider_rot.configure(number_of_steps=359)

        self.slider_rot_label = ctk.CTkLabel(master=rotation_frame, text=f'{slider.get():.0f}%', width=20, height=20)
        self.slider_rot_label.grid(row=0, column=2, padx=5, pady=10)

        slider_rot_text_label = ctk.CTkLabel(master=rotation_frame, text='Rotation', width=10, height=20)
        slider_rot_text_label.grid(row=0, column=0, padx=5, pady=10)

        self.add_watermark()

    def slider_label_conf(self,value):
        self.slider_label.configure(text=f"{value:.0f}%")

    def slider_opa_label_conf(self, value):
        self.slider_opa_label.configure(text=f"{value:.0f}%")

    def slider_rot_label_conf(self, value):
        self.slider_rot_label.configure(text=f"{value:.0f}%")





    def add_watermark(self):
        self.watermark = ctk.CTkLabel(self.image_frame, text='Your text',width=50,height=50,font=('Arial',50),anchor='center',fg_color='transparent')
        self.watermark.pack()
    def watermark_image(self):
        watermarked_image = add_text_watermark(self.image)

        # Convert to Tkinter image
        tk_image = ctk.CTkImage(light_image=watermarked_image, dark_image=watermarked_image, size=(600, 600))

        # Display in Label

        label = ctk.CTkLabel(self.image_frame,text='', image=tk_image)
        label.pack()



if __name__ == "__main__":
    app = MyApp()
    app.run()