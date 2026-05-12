import json
import random
import tkinter as tk
from tkinter import ttk, messagebox
import akinator
EXPORT_FILE = "genie_top_matches.json"
class Pykinator:
    def __init__(self, language="en"):
        self.language = language
        self.aki = akinator.Akinator()

    def start(self):
        try:
            self.aki.start_game(language=self.language)
        except TypeError:
            self.aki.start_game()

    def get_question(self):
        return self.aki.question

    def answer(self, choice):
        answers = {
            "yes": "yes",
            "no": "no",
            "idk": "i don't know",
            "probably": "probably",
            "probably_not": "probably not"
        }
        self.aki.answer(answers[choice])

    def get_progress(self):
        return float(getattr(self.aki, "progression", 0.0))

    def is_finished(self):
        return self.get_progress() >= 85

    def guess(self):
        result = self.aki.win()

        return {
            "name": getattr(self.aki, "name", result.get("name", "Unknown")),
            "description": getattr(
                self.aki,
                "description",
                result.get("description", "")
            ),
            "confidence": self.get_progress(),
            "photo": getattr(
                self.aki,
                "picture",
                result.get("absolute_picture_path", "")
            )
        }


class PykinatorUI:
    def __init__(self, root):
        self.root = root
        self.root.title("🔮 Pykinator")
        self.root.geometry("900x600")
        self.root.configure(bg="#1f0f08")
        self.root.minsize(820, 560)

        self.game = None
        self.last_guess = None
        self.typing_job = None
        self.float_offset = 0
        self.float_direction = 1

        self.build_ui()
        self.animate_genie()

    def build_ui(self):
        header = tk.Frame(self.root, bg="#341a0f")
        header.pack(fill="x", padx=12, pady=12)

        self.genie_label = tk.Label(
            header,
            text="🧞",
            font=("Segoe UI Emoji", 42),
            bg="#341a0f",
            fg="#ffd57a",
        )
        self.genie_label.pack(side="left", padx=(10, 20))

        tk.Label(
            header,
            text="Pykinator",
            font=("Segoe UI", 24, "bold"),
            bg="#341a0f",
            fg="#ffd57a",
        ).pack(side="left")

        right = tk.Frame(header, bg="#341a0f")
        right.pack(side="right", padx=10)

        self.language_var = tk.StringVar(value="English")
        self.language_box = ttk.Combobox(
            right,
            values=["English", "French", "Spanish"],
            textvariable=self.language_var,
            state="readonly",
            width=12,
        )
        self.language_box.pack(side="left", padx=6)

        self.start_button = tk.Button(
            right,
            text="Start",
            command=self.start_game,
            bg="#7a3f1f",
            fg="white",
            width=10,
        )
        self.start_button.pack(side="left", padx=6)

        self.reset_button = tk.Button(
            right,
            text="Reset",
            command=self.reset_game,
            bg="#6a2f14",
            fg="white",
            width=10,
        )
        self.reset_button.pack(side="left", padx=6)

        content = tk.Frame(self.root, bg="#1f0f08")
        content.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.question_label = tk.Label(
            content,
            text="Press Start to begin.",
            font=("Segoe UI", 20, "italic"),
            bg="#1f0f08",
            fg="#ffecd6",
            wraplength=760,
            justify="center",
        )
        self.question_label.pack(pady=(40, 20))

        self.progress_bar = ttk.Progressbar(
            content,
            orient="horizontal",
            mode="determinate",
            maximum=100,
            length=700,
        )
        self.progress_bar.pack(pady=10)

        self.progress_label = tk.Label(
            content,
            text="0.0%",
            font=("Segoe UI", 11),
            bg="#1f0f08",
            fg="#ffd1a3",
        )
        self.progress_label.pack()

        self.confidence_label = tk.Label(
            content,
            text="",
            font=("Segoe UI", 11, "italic"),
            bg="#1f0f08",
            fg="#ffd1a3",
        )
        self.confidence_label.pack(pady=(6, 16))

        button_grid = tk.Frame(content, bg="#1f0f08")
        button_grid.pack(pady=10)

        options = [
            ("✅ Yes", "yes", "#2a7a2a"),
            ("❌ No", "no", "#a12b2b"),
            ("🤔 I Don't Know", "idk", "#555555"),
            ("👍 Probably", "probably", "#5e32a3"),
            ("👎 Probably Not", "probably_not", "#805020"),
        ]

        self.answer_buttons = []

        for i, (text, value, color) in enumerate(options):
            button = tk.Button(
                button_grid,
                text=text,
                command=lambda v=value: self.submit_answer(v),
                bg=color,
                fg="white",
                width=18,
                height=2,
            )
            button.grid(row=i // 2, column=i % 2, padx=10, pady=10)
            self.answer_buttons.append(button)

        self.result_label = tk.Label(
            content,
            text="",
            font=("Segoe UI", 12, "bold"),
            bg="#1f0f08",
            fg="#fff2cc",
            wraplength=760,
            justify="center",
        )
        self.result_label.pack(pady=(20, 10))

        footer = tk.Frame(content, bg="#1f0f08")
        footer.pack(pady=10)

        self.play_again_button = tk.Button(
            footer,
            text="Play Again",
            command=self.start_game,
            bg="#7a4b2b",
            fg="white",
            width=12,
            state="disabled",
        )
        self.play_again_button.pack(side="left", padx=6)

        self.export_button = tk.Button(
            footer,
            text="Export",
            command=self.export_result,
            bg="#5b3b2a",
            fg="white",
            width=12,
        )
        self.export_button.pack(side="left", padx=6)

        self.set_answer_buttons("disabled")

    def animate_genie(self):
        self.float_offset += self.float_direction * 0.6

        if abs(self.float_offset) > 6:
            self.float_direction *= -1

        try:
            self.genie_label.pack_configure(
                pady=10 + int(self.float_offset)
            )
        except Exception:
            pass

        self.root.after(120, self.animate_genie)

    def type_text(self, text, callback=None):
        if self.typing_job:
            try:
                self.root.after_cancel(self.typing_job)
            except Exception:
                pass

        self.question_label.config(text="")
        index = 0

        def step():
            nonlocal index

            if index < len(text):
                current = self.question_label.cget("text") + text[index]
                self.question_label.config(text=current)
                index += 1
                self.typing_job = self.root.after(
                    12 + random.randint(0, 8),
                    step
                )
            else:
                self.typing_job = None
                if callback:
                    callback()

        step()

    def set_answer_buttons(self, state):
        for button in self.answer_buttons:
            button.config(state=state)

    def start_game(self):
        languages = {
            "English": "en",
            "French": "fr",
            "Spanish": "es",
        }

        language = languages.get(
            self.language_var.get(),
            "en"
        )

        try:
            self.game = Pykinator(language)
            self.game.start()
        except Exception as error:
            messagebox.showerror(
                "Akinator Error",
                f"Failed to connect to Akinator.\n\n{error}"
            )
            return

        self.last_guess = None
        self.result_label.config(text="")
        self.progress_bar["value"] = 0
        self.progress_label.config(text="0.0%")
        self.confidence_label.config(text="")

        self.start_button.config(state="disabled")
        self.language_box.config(state="disabled")
        self.play_again_button.config(state="disabled")

        self.type_text(
            self.game.get_question(),
            lambda: self.set_answer_buttons("normal")
        )

    def submit_answer(self, choice):
        if not self.game:
            return

        self.set_answer_buttons("disabled")

        try:
            self.game.answer(choice)
        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Failed to send answer.\n\n{error}"
            )
            self.reset_game()
            return

        progress = self.game.get_progress()

        self.progress_bar["value"] = progress
        self.progress_label.config(text=f"{progress:.1f}%")

        if progress < 20:
            confidence = "Confidence: low — still exploring."
        elif progress < 40:
            confidence = "Confidence: moderate — narrowing it down."
        elif progress < 60:
            confidence = "Confidence: high — getting closer!"
        elif progress < 80:
            confidence = "Confidence: very high — almost certain!"
        else:
            confidence = "Confidence: extremely high — I think I know it!"

        self.confidence_label.config(text=confidence)

        if self.game.is_finished():
            self.show_guess()
        else:
            self.type_text(
                self.game.get_question(),
                lambda: self.set_answer_buttons("normal")
            )

    def show_guess(self):
        messages = [
            "Hmm… interesting…",
            "I'm narrowing it down…",
            "I know who you're thinking of!",
        ]

        def animate(index=0):
            if index < len(messages):
                self.type_text(
                    messages[index],
                    lambda: self.root.after(
                        700,
                        lambda: animate(index + 1)
                    )
                )
            else:
                self.root.after(400, self.reveal_guess)

        animate()

    def reveal_guess(self):
        try:
            self.last_guess = self.game.guess()
        except Exception as error:
            messagebox.showerror(
                "Error",
                f"Failed to get final guess.\n\n{error}"
            )
            self.reset_game()
            return

        guess = self.last_guess

        def finish():
            self.result_label.config(
                text=(
                    f"Description: {guess['description']}\n"
                    f"Confidence: {guess['confidence']:.1f}%"
                )
            )

            self.play_again_button.config(state="normal")
            self.start_button.config(state="normal")
            self.language_box.config(state="readonly")
            self.set_answer_buttons("disabled")

        self.type_text(
            f"Is it… {guess['name']}?",
            finish
        )

    def export_result(self):
        if not self.last_guess:
            messagebox.showinfo(
                "No Guess",
                "Play a game first before exporting."
            )
            return

        try:
            with open(
                EXPORT_FILE,
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    self.last_guess,
                    file,
                    indent=2,
                    ensure_ascii=False
                )

            messagebox.showinfo(
                "Exported",
                f"Saved to {EXPORT_FILE}"
            )
        except Exception as error:
            messagebox.showerror(
                "Export Error",
                str(error)
            )

    def reset_game(self):
        self.game = None
        self.last_guess = None

        if self.typing_job:
            try:
                self.root.after_cancel(self.typing_job)
            except Exception:
                pass
            self.typing_job = None

        self.question_label.config(
            text="Press Start to begin."
        )
        self.result_label.config(text="")
        self.progress_bar["value"] = 0
        self.progress_label.config(text="0.0%")
        self.confidence_label.config(text="")

        self.start_button.config(state="normal")
        self.language_box.config(state="readonly")
        self.play_again_button.config(state="disabled")

        self.set_answer_buttons("disabled")
def main():
    root = tk.Tk()

    try:
        style = ttk.Style(root)
        style.theme_use("clam")
    except Exception:
        pass

    PykinatorUI(root)
    root.mainloop()
if __name__ == "__main__":
    main()