# Game screen: shows questions/options, checks answers, updates winnings, ends game


# Import Tkinter to build the GUI (buttons, labels, frames).
import tkinter as tk
from tkinter import messagebox
from typing import TYPE_CHECKING, List, Dict




from data.constants import PRIZES       # Importing the prize structure for the game
from data.db import fetch_game_questions            # Function to fetch game questions from the database
from lifelines.strategies import FiftyFiftyStrategy, LifelineContext



if TYPE_CHECKING:
    from app import App
    from screens.result_screen import ResultScreen



# This screen is the main game screen: shows the current question, shows 4 answer buttons, checks if the answer is correct, updates money and question number, can finish the game and go to ResultScreen
class GameScreen(tk.Frame):



    def __init__(self, parent: tk.Widget, app: "App") -> None:                             # This run only one time, when the app starts, it creates all GUI elements: labels, buttons, frames.
        super().__init__(parent)
        self.app = app

        self.game_questions: List[Dict] = []
        self._loaded_run_id: int | None = None
        self._rendered_question_token: tuple[int, int] | None = None
        self._lifeline_context = LifelineContext(FiftyFiftyStrategy())




        content = tk.Frame(self)                # Create an empty container to hold all other GUI elements
        content.pack(expand=True)





        self.header = tk.Label(content, text="", font=("Arial", 12, "bold"))                # Header label showing player name, question number, next prize, current winnings (also font settings)
        self.header.pack(pady=(0, 12))

        self.question_label = tk.Label(         # Create label to show the question text
            content,
            text="",
            font=("Arial", 16, "bold"),         # font Arial, size 16 and bold style
            wraplength=660,                      # Wrap text to fit within 660 pixels
            justify="center",                   # Position: center text inside label
        )
        self.question_label.pack(pady=(0, 14))

        self.answer_frame = tk.Frame(content)
        self.answer_frame.pack(pady=(0, 14))        # Positioning the frame





        self.answer_buttons: list[tk.Button] = []
        for i in range(4):          # Create cycle for 4 buttons for the answer options
            btn = tk.Button(
                self.answer_frame,
                text=f"Option {i + 1}",
                width=38,
                height=2,
            )
            btn.grid(row=i // 2, column=i % 2, padx=10, pady=8)
            self.answer_buttons.append(btn)

        bottom = tk.Frame(content)
        bottom.pack()

        lifeline_group = tk.Frame(
            bottom, bg="#eef4ff", padx=12, pady=10,
            highlightbackground="#bfd0ec", highlightthickness=1,
        )
        lifeline_group.grid(row=0, column=0, padx=(0, 12), sticky="n")
        lifeline_group.grid_columnconfigure(0, minsize=200)
        lifeline_group.grid_rowconfigure(1, minsize=56)

        self.lifeline_btn = tk.Button(
            lifeline_group, text="50/50", width=16,
            font=("Arial", 11, "bold"),
            bg="#1f5fbf", fg="white",
            activebackground="#184a96", activeforeground="white",
            disabledforeground="#475569",
            relief="flat", borderwidth=0, padx=8, pady=7,
            highlightthickness=2, highlightbackground="#eef4ff",
            highlightcolor="#0f172a",
            state="disabled", takefocus=False,
        )
        self.lifeline_btn.grid(row=0, column=0, sticky="ew")

        self.lifeline_status = tk.Label(
            lifeline_group, text="", font=("Arial", 10),
            bg="#eef4ff", fg="#1e3a5f",
            wraplength=190, justify="left", anchor="w",
        )
        self.lifeline_status.grid(row=1, column=0, sticky="new", pady=(8, 0))

        self.take_btn = tk.Button(
            bottom, text="Take money", width=16, command=self.take_money,
        )
        self.take_btn.grid(row=0, column=1, padx=8, pady=(11, 0), sticky="n")

        tk.Button(
            bottom, text="Menu", width=16,
            command=lambda: self.app.show("MainMenu"),
        ).grid(row=0, column=2, padx=8, pady=(11, 0), sticky="n")

    def on_show(self) -> None:
        if self._loaded_run_id != self.app.game_run_id:
            self.game_questions = []
            try:
                self.game_questions = fetch_game_questions()
            except ValueError as ex:
                messagebox.showerror("DB error", str(ex))
                self.app.show("MainMenu")
                return
            self._loaded_run_id = self.app.game_run_id
            self.app.game_active = True

        self.render_question()

    def current_question_token(self) -> tuple[int, int] | None:
        """Return the active game and question identity for a UI callback."""
        index = self.app.current_index
        if (
            self.app.game_active
            and self._loaded_run_id == self.app.game_run_id
            and 0 <= index < len(self.game_questions)
        ):
            return self.app.game_run_id, index
        return None

    def activate_5050(self, question_token: tuple[int, int] | None) -> str | None:
        """Spend 50/50 for the given question, or return a rejection message."""
        current = self.current_question_token()
        if current is None or question_token != current:
            return "This question is no longer active."
        if not self.app.lifeline_available:
            return "50/50 has already been used."

        question = self.game_questions[current[1]]
        if not isinstance(question, dict):
            return "Invalid question data."
        options = question.get("options")
        correct = question.get("correct")
        if (
            not isinstance(options, (list, tuple))
            or len(options) != 4
            or any(not isinstance(option, str) or not option.strip() for option in options)
            or len({option.strip() for option in options}) != 4
            or type(correct) is not int
            or not 0 <= correct < 4
        ):
            return "Invalid question data."

        original_slots = (0, 1, 2, 3)
        slots = list(original_slots)
        failure = "50/50 could not be applied. Please try again."
        try:
            result = self._lifeline_context.use_lifeline(slots, correct, True)
        except Exception:
            return failure
        if not isinstance(result, dict) or tuple(slots) != original_slots:
            return failure

        visible = result.get("visible_options")
        if (
            result.get("lifeline_available") is not False
            or not isinstance(result.get("message"), str)
            or not isinstance(visible, (list, tuple))
            or len(visible) != 2
            or any(type(slot) is not int or slot not in original_slots for slot in visible)
            or visible[0] == visible[1]
            or correct not in visible
        ):
            return failure

        hidden = frozenset(original_slots).difference(visible)
        self.app.hidden_answer_indices, self.app.lifeline_available = hidden, False
        return None

    def use_5050(self, question_token: tuple[int, int] | None) -> None:
        feedback = self.activate_5050(question_token)
        if feedback is not None:
            self.lifeline_status.config(text=feedback, fg="#9b1c1c")
            return
        self.render_question()


    def render_question(self) -> None:
        token = self.current_question_token()
        if token is None:
            return
        _, i = token
        next_prize = PRIZES[i] if i < len(PRIZES) else PRIZES[-1]



# Update header text with player name, question number, next prize, current winnings
        self.header.config( 
            text=(
                f"Player: {self.app.player_name}  |  "
                f"Question: {i + 1}/10  |  "
                f"Next: €{next_prize}  |  "
                f"Current: €{self.app.current_win}"
            )
        )


# Enable or disable the Take money button based on current winnings
        self.take_btn.config(state=("normal" if self.app.current_win >= 100 else "disabled"))


# Get the current question and update the question label and answer buttons
        q = self.game_questions[i]
        self.question_label.config(text=q["text"])

        for idx, option in enumerate(q["options"]):
            button = self.answer_buttons[idx]
            hidden = idx in self.app.hidden_answer_indices
            button.config(text="" if hidden else option, state="disabled" if hidden else "normal")
            if token != self._rendered_question_token:
                old_command = str(button.cget("command"))
                button.config(command=lambda slot=idx, question=token: self.choose(slot, question))
                if old_command:
                    button.deletecommand(old_command)

        if token != self._rendered_question_token:
            old_command = str(self.lifeline_btn.cget("command"))
            self.lifeline_btn.config(
                command=lambda question=token: self.use_5050(question),
            )
            if old_command:
                self.lifeline_btn.deletecommand(old_command)

        self._rendered_question_token = token
        available = self.app.lifeline_available
        self.lifeline_btn.config(
            text="50/50" if available else "50/50 used",
            state="normal" if available else "disabled",
            takefocus=available,
            bg="#1f5fbf" if available else "#dbe3ee",
        )
        self.lifeline_status.config(
            text=("50/50 available (once per game)." if available
                  else "50/50 used for this game."),
            fg="#1e3a5f" if available else "#475569",
        )



# When an answer is chosen, check if it's correct, update winnings and question number or finish the game
    def choose(self, idx: int, question_token: tuple[int, int] | None = None) -> None:
        current = self.current_question_token()
        if current is None or (question_token is not None and question_token != current):
            return
        if type(idx) is not int or not 0 <= idx < 4 or idx in self.app.hidden_answer_indices:
            return
        _, i = current
        q = self.game_questions[i]
        correct = q["correct"]

        if idx == correct:
            self.app.current_win = PRIZES[i]
            self.app.current_index += 1
            self.app.hidden_answer_indices = frozenset()


            
# if,else: After 10 questions finish text
            if self.app.current_index >= 10:
                self.finish("You won!", f"You won €{self.app.current_win}. Congratulations!")
            else:
                self.render_question()

# if,else: If player lose, show this message:
        else:
            self.app.current_win = 0
            self.finish("Game over", "Wrong answer. Your winnings are lost.")



#Player choose take money option, show this message:
    def take_money(self) -> None:
        if self.current_question_token() is None:
            return
        self.finish("You took the money", f"You took €{self.app.current_win}. Game finished.")



# Show last screen with result message:
    def finish(self, title: str, message: str) -> None:
        result_frame: "ResultScreen" = self.app.frames["ResultScreen"]  # type: ignore[assignment]
        result_frame.set_result(title, message)
        self.app.show("ResultScreen")
