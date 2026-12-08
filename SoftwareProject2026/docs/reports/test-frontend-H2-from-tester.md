# H2 Frontend Review — Tester

I reviewed the [H2 Frontend changes](https://github.com/Stepigor98/MillionaireQuiz/compare/e32ec3bedaa40509fc213bd431941d56ec19ab50...d140646e4dacd8f9aae21552696d6e65dd88517b), including the Tkinter 50/50 button and its connection to the Backend.

I personally launched the desktop app. I checked that 50/50 left one correct and one incorrect answer, and that I could take the money before or after using it. I could use 50/50 only once per game. Starting a new game made it available again for one use. I found no issues in those scenarios.

AI-assisted checks on `d140646e4dacd8f9aae21552696d6e65dd88517b` passed all 12 unit tests and the Tkinter smoke test. They verified that the button called the Backend, kept answers in their original positions and allowed a safe retry after a failed request. The checks also covered duplicate labels and keyboard activation at 760 × 550.

**Decision: Accepted.**
