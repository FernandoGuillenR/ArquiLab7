"""
Calcula disponibilidad y confiabilidad a partir de un CSV:
timestamp,status
2025-10-02T19:00:00,1
2025-10-02T19:05:00,0
...
status=1 up, 0 down
"""
import pandas as pd
import sys

def main(path):
    df = pd.read_csv(path, parse_dates=['timestamp'])
    df = df.sort_values('timestamp').reset_index(drop=True)
    if len(df) < 2:
        print("Archivo insuficiente")
        return
    # Suponemos muestreo regular
    dt = (df['timestamp'].diff().dropna().dt.total_seconds().median())
    up_minutes = df['status'].sum() * (dt/60)
    down_minutes = (len(df)-df['status'].sum()) * (dt/60)
    availability = up_minutes / (up_minutes + down_minutes) if (up_minutes + down_minutes) else 0

    # Identificar ciclos de fallas
    failures = ((df['status'].shift(1)==1) & (df['status']==0)).sum()
    recoveries = ((df['status'].shift(1)==0) & (df['status']==1)).sum()
    # tiempo total up dividido entre número de fallas = MTBF aproximado
    mtbf = (up_minutes / failures) if failures else float('inf')
    # tiempo total down dividido entre número de recuperaciones = MTTR aprox
    mttr = (down_minutes / recoveries) if recoveries else 0.0

    print(f"Availability: {availability:.5f} ({availability*100:.2f}%)")
    print(f"MTBF (min): {mtbf:.2f}")
    print(f"MTTR (min): {mttr:.2f}")

if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv)>1 else "uptime_sample.csv"
    main(path)
