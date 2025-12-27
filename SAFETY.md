# KeyMouse Safety Features

KeyMouse grabs the keyboard exclusively when the overlay is active. To prevent lockup situations, multiple safety mechanisms are in place:

## Safety Mechanisms

### 1. **Ctrl+C Emergency Exit**
- Press `Ctrl+C` at any time to immediately exit the application
- The signal handler will release keyboard suppression before shutting down
- This works even if the overlay is stuck or in an error state

### 2. **Automatic Timeout (30 seconds)**
- If the overlay remains active for more than 30 seconds continuously, the keyboard is automatically released
- A warning message is displayed when this happens
- You can press the trigger key again to reactivate
- This prevents permanent lockup if the cancel key isn't working

### 3. **Exception Handling**
- Any unhandled exception in the key event handler automatically triggers an emergency keyboard release
- Errors are logged to the console
- The application continues running in a safe state after recovery

### 4. **Clean Shutdown**
- When the application exits normally or via Ctrl+C, keyboard suppression is guaranteed to be released
- Multiple fallback attempts ensure cleanup even if errors occur during shutdown

## How Keyboard Suppression Works

- **When INACTIVE**: All keys pass through normally to other applications
- **When ACTIVE** (overlay visible): ALL keyboard events are suppressed/grabbed
  - No keys reach other applications
  - You cannot accidentally type in background windows
  - Cancel key (`Escape` by default) or any action key will close the overlay

## What to Do If You Get Stuck

If you encounter any issues:

1. **First**: Press your cancel key (default: `Escape`)
2. **If that doesn't work**: Press `Ctrl+C` in the terminal where KeyMouse is running
3. **If terminal is inaccessible**: Wait 30 seconds for automatic timeout
4. **If all else fails**: Switch to a different TTY with `Ctrl+Alt+F2`, login, and kill the process:
   ```bash
   pkill -9 keymouse
   # or find the specific process
   ps aux | grep keymouse
   kill -9 <PID>
   ```

## Testing Safety Features

You can test the safety mechanisms:

1. **Test Ctrl+C**: Start KeyMouse, activate overlay, press Ctrl+C in terminal
2. **Test timeout**: Start KeyMouse, activate overlay, wait 30+ seconds
3. **Test normal cancel**: Activate overlay, press Escape

All three methods should properly release the keyboard.

## Adjusting the Timeout

If 30 seconds is too short for your use case, you can modify it in the code:

In `src/keymouse/app.py`, change:
```python
self._max_suppress_duration = 30.0  # Change this value (in seconds)
```

**Warning**: Setting this too high reduces the safety benefit. We recommend keeping it under 60 seconds.
