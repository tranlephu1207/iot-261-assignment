// Script Filter after the Post telemetry branch of Message Type Switch.
return metadata.deviceName === "Room-Environment" &&
    typeof msg.temperature === "number" && isFinite(msg.temperature);
