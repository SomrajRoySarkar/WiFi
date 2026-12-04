cat > docs/RESULTS.md <<'EOF'
# ResQSense — Preliminary Wi-Fi Movement Baseline

## Experiment
The prototype collected 636 Wi-Fi RSSI observations across six labelled sessions:
three stationary and three moving sessions.

The observations were divided into 48 windows of 15 seconds:
- 24 stationary windows
- 24 moving windows

## Validation
Leave-One-Session-Out validation was used to test generalization to sessions
not included in training.

## Results
- Window-level accuracy: 47.9%
- Stationary F1-score: 0.51
- Moving F1-score: 0.44
- Session-level correct classifications: 2 of 6

## Interpretation
The baseline did not demonstrate reliable movement classification.
Its performance is approximately at chance level, indicating that the current
Wi-Fi RSSI features and dataset are insufficient for dependable classification.

## Limitations
This is a small preliminary experiment using ambient Wi-Fi RSSI measurements.
It does not detect people, victims, or people under rubble, and it is not a
rescue detector. Results may be affected by the environment, access points,
interference, and the limited number of sessions.

Further data collection and controlled experiments are required.
EOF