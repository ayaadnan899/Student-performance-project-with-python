import pandas as pd
import numpy as np

np.random.seed(42)
n = 500

data = {
    "StudentID": range(1, n+1),
    "Age": np.random.randint(17, 25, n),
    "Gender": np.random.choice(["Male", "Female"], n),
    "Class": np.random.choice(["L1", "L2", "L3"], n),
    "StudyHours": np.random.randint(1, 6, n),
    "TotalAbsences": np.random.randint(0, 25, n),
    "LateCount": np.random.randint(0, 15, n),
    "ScanType": np.random.choice(["QR", "Carte", "Biométrie"], n),
    "FeesPaid": np.random.choice(["Yes", "No"], n, p=[0.85, 0.15]),
    "FamilySupport": np.random.choice(["Faible", "Moyen", "Fort"], n),
    "MathScore": np.random.randint(5, 20, n),
    "CSScore": np.random.randint(5, 20, n),
}

df = pd.DataFrame(data)

df["Average"] = (df["MathScore"] + df["CSScore"]) / 2
df["AttendanceRate"] = 1 - (df["TotalAbsences"] / 30)
df["Success"] = (df["Average"] >= 10).astype(int)

df.to_csv(r'C:\Users\hp\Desktop\student_perf\student-mat.csv', sep=";", index=False)

print("✅ Dataset scolarite_scan.csv généré")