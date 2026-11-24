import serial
import argparse
from prompt_toolkit import PromptSession
from prompt_toolkit.patch_stdout import patch_stdout
from serial_manager import SerialManager
from command_handler import build_command

def main() -> int:
    parser = argparse.ArgumentParser(description = "ESPNow USB Serial Gateway")
    parser.add_argument("--port", required = True, help = "MacBook serial port, for example /dev/cu.usbmodem101")
    parser.add_argument("--baud", type = int, default = 115200)
    args = parser.parse_args()

    serial_manager = SerialManager(args.port, args.baud)
    prompt = PromptSession("> ")

    try:
        serial_manager.open()
        def receive_line(line: str) -> None:
            with patch_stdout():
                print(line)

        serial_manager.start_reader(receive_line)

        print(f"Connected to {args.port} at {args.baud} baud")
        print("Type the command, then press Enter")
        print("Example: NODE1 LED ON")

        while True:
            try:
                with patch_stdout():
                    user_input = prompt.prompt()

            except EOFError:
                break

            if user_input.strip().lower() in {"quit", "exit"}:
                break

            parts = user_input.strip().split()

            if len(parts) == 1:
                target = "ALL"
                command = parts[0]
                parameters = []

            elif len(parts) >= 2:
                target, command = parts[:2]
                parameters = parts[2:]

            else:
                print("Usage: NODE1 PING")
                continue

            try:
                serial_manager.send_line(build_command(target, command, *parameters))

            except ValueError as error:
                print(error)
                continue

    except KeyboardInterrupt:
        print("\nGateway is stopping...")

    except serial.SerialException as error:
        print(f"Serial error: {error}")
        return 1
    
    finally:
        serial_manager.close()

    return 0

if __name__ == "__main__":
    raise SystemExit(main())
