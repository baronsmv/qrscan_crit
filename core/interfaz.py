import tkinter as tk


class CuentaRegresiva:
    def __init__(self, root: tk.Tk, segundos_iniciales: int, font: str, font_size: int):
        self.root = root
        self.root.attributes("-fullscreen", True)
        self.segundos_restantes = segundos_iniciales

        # Configurar ventana
        self.root.title("Cuenta Regresiva")
        self.root.geometry("300x150")

        # Crear etiqueta para mostrar el tiempo
        self.texto = tk.Label(root, text="Hola", font=(font, font_size))
        self.cuenta_regresiva = tk.Label(root, text="", font=(font, font_size)).config(
            text="Hola"
        )
        self.cuenta_regresiva.pack(expand=True)

        # Iniciar la cuenta regresiva
        self.actualizar_tiempo()

        # Salir con Escape
        self.root.bind("<Escape>", lambda e: self.root.destroy())

    def actualizar_tiempo(self):
        if self.segundos_restantes >= 0:
            segundos = self.segundos_restantes % 60
            tiempo_formateado = segundos
            self.cuenta_regresiva.config(text=tiempo_formateado)
            self.segundos_restantes -= 1
            self.root.after(1000, self.actualizar_tiempo)  # Llama de nuevo en 1 segundo
        else:
            self.cuenta_regresiva.config(text="¡Tiempo!")


if __name__ == "__main__":
    root = tk.Tk()
    app = CuentaRegresiva(
        root, segundos_iniciales=10, font="Helvetica", font_size=48
    )  # 10 segundos
    root.mainloop()
