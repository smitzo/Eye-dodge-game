# Sensor Controls

Eye Dodge Arcade supports keyboard and mouse by default. Webcam controls are optional and can be enabled at launch:

```bash
python -m eye_dodge --sensors
```

or toggled from the menu with `H`.

## Gestures

- Eye gaze: moves the player toward the iris position.
- Index finger: moves the player toward the fingertip position.
- Pinch: dashes and briefly protects the player.
- Open palm: confirms menu choices, resumes, or restarts.

## Good Play Conditions

- Keep your face or hand in the camera frame.
- Use steady front lighting.
- Keep the background simple when using hand control.
- If tracking drops, keyboard and mouse remain active immediately.

## Optional Dependencies

The base game does not require camera libraries. Install sensor extras only when you want webcam control:

```bash
pip install -e ".[sensors]"
```
