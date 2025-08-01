import pygame
import tkinter as tk

def test_controller_gui():
    pygame.init()
    pygame.joystick.init()

    if pygame.joystick.get_count() == 0:
        print("Nessun controller rilevato.")
        return

    controller = pygame.joystick.Joystick(0)
    controller.init()
    name = controller.get_name()

    root = tk.Tk()
    root.title(f"Test Controller: {name}")

    axes_labels = []
    buttons_labels = []
    dpad_label = tk.Label(root, text="D-pad: (0, 0)", font=("Arial", 12))
    dpad_label.pack(pady=5)

    axes_frame = tk.LabelFrame(root, text="Assi")
    axes_frame.pack(fill="x", padx=10, pady=5)
    for i in range(controller.get_numaxes()):
        lbl = tk.Label(axes_frame, text=f"Asse {i}: 0.00", font=("Arial", 12), anchor="w")
        lbl.pack(fill="x")
        axes_labels.append(lbl)

    buttons_frame = tk.LabelFrame(root, text="Pulsanti")
    buttons_frame.pack(fill="x", padx=10, pady=5)
    for i in range(controller.get_numbuttons()):
        lbl = tk.Label(buttons_frame, text=f"Pulsante {i}: 0", font=("Arial", 12), anchor="w")
        lbl.pack(fill="x")
        buttons_labels.append(lbl)

    mapping_text = (
        "Mappatura Controller:\n"
        "- Analogico sinistro: asse 0 (vert), asse 1 (orizz)\n"
        "- Analogico destro: asse 4 (vert), asse 3 (orizz)\n"
        "- Pressione analogico dx: button 10\n"
        "- Pressione analogico sx: button 9\n"
        "- Tasti: X=0, O=1, Triangolo=2, Quadrato=3\n"
        "- Start=7, Select=6\n"
        "- LT=asse 2, RT=asse 5\n"
        "- LB=button 4, RB=button 5"
    )
    mapping_label = tk.Label(root, text=mapping_text, font=("Arial", 10), fg="blue", justify="left")
    mapping_label.pack(pady=5)

    def update():
        pygame.event.pump()
        for i, lbl in enumerate(axes_labels):
            val = controller.get_axis(i)
            lbl.config(text=f"Asse {i}: {val:.2f}")
        for i, lbl in enumerate(buttons_labels):
            val = controller.get_button(i)
            lbl.config(text=f"Pulsante {i}: {val}")
        dpad = controller.get_hat(0) if controller.get_numhats() > 0 else (0, 0)
        dpad_label.config(text=f"D-pad: {dpad}")
        root.after(100, update)

    update()
    root.mainloop()
    pygame.quit()

if __name__ == "__main__":
    test_controller_gui()
