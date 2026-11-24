VALID_TARGETS = {"ALL", "NODE1", "NODE2"}
VALID_COMMANDS = {"PING", "LED_ON", "LED_OFF", "NEO_ON", "NEO_OFF", "RGB"}

def build_command(target: str, command: str, *parameters: str) -> str:
    target = target.upper()
    command = command.upper()

    if target not in VALID_TARGETS:
        raise ValueError(f"Invalid target: {target}")

    if command not in VALID_COMMANDS:
        raise ValueError(f"Invalid command: {command}")

    if target == "ALL":
        if len(parameters) != 3:
            if command == "RGB":
                raise ValueError("NEO_RGB requires R G B values")

            if len(parameters) != 0:
                raise ValueError(f"{command} does not accept parameters")

            return command

    if command == "RGB":
        if len(parameters) != 3:
            raise ValueError("NEO_RGB requires R G B values")

        rgb = []
        for value in parameters:
            component = int(value)

            if component < 0 or component > 255:
                raise ValueError("RGB values must be 0-255")

            rgb.append(str(component))

        return f"{target} RGB {' '.join(rgb)}"

    return f"{target} {command}"
