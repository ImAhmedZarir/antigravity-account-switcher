# Contributing to Antigravity Account Switcher

First off, thank you for considering contributing to Antigravity Account Switcher!

This project is maintained by Ahmed Ishtiaque Zarir (https://ahmedishtiaquezarir.pro.bd/) and open-sourced under the MIT License.

## Guiding Principles

1. Zero Bloat & Standard Library Priority:
   * Keep external dependencies at zero for runtime execution.
   * Prefer Python standard library (`http.server`, `urllib`, `ctypes`, `threading`, `socket`) and standard Web APIs (`fetch`, WebGL, CSS variables).
2. Zero-Bug Defensive Engineering:
   * Validate all inputs at trust boundaries.
   * Handle edge cases defensively (process termination, socket conflicts, missing registry keys).
   * Guard null/undefined properties with optional chaining and fallback values.
3. Silent Native Process Execution:
   * Never invoke shell commands (`tasklist`, `taskkill`) that cause console flashing.
   * Use direct Win32 APIs via ctypes (`CreateToolhelp32Snapshot`, `OpenProcess`, `TerminateProcess`).
4. Aesthetic Integrity:
   * Maintain the Pitch Black OLED (#000000) canvas and Solid Glass material design.
   * Absolutely NO emojis in UI components, console outputs, or documentation. Use clean SVG vector icons.

## Development Setup

1. Clone or download the repository:
   ```bash
   git clone https://github.com/<your-username>/antigravity-account-switcher.git
   cd antigravity-account-switcher
   ```

2. Run the application in desktop mode:
   ```bash
   python desktop_app.py
   ```
   Or launch the web controller:
   ```bash
   python web_server.py --port 52888
   ```

3. Build the standalone Windows executable:
   ```bash
   pip install pyinstaller
   python build_exe.py
   ```

## Pull Request Guidelines

1. Create a feature branch:
   ```bash
   git checkout -b feature/your-feature-name
   ```
2. Make your changes adhering to PEP 8 standards and the guidelines above.
3. Verify your change manually: start the web dashboard (`python web_server.py`) and the CLI (`python cli.py status`) and confirm both work. There is no automated test suite yet; if you add one, document how to run it here.
4. Commit your changes with descriptive commit messages:
   ```bash
   git commit -m "fix: handle missing credential entry on switch"
   ```
5. Push to your branch and open a Pull Request.

## Code of Conduct

Be respectful, constructive, and helpful across all issues and pull requests.
