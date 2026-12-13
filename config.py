"""Proje sabitleri (TRD §1). Saat farkı ve kategori eşlemesi Faz 2'de eklenecek."""

SEED = 42  # K-24

WINDOW_HOURS = 24  # kayan pencere uzunluğu
MAX_ANCHORS_PER_USER = 168  # eğitimde kullanıcı başına en fazla saatlik çapa (K-36)

THRESHOLD_DEFAULT = 70  # risk eşiği, % (K-06)
THRESHOLD_MIN = 50
THRESHOLD_MAX = 95

WHATIF_HORIZON_MIN = 240  # What-If ufku, dk (K-40)
WHATIF_STEP_MIN = 5
