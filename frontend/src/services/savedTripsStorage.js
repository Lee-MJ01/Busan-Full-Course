// 저장된 여행 계획(스냅샷) 목록. useTravelPlan이 다루는 "현재 편집 중인 계획"과는
// 별개로, sessionStorage에 이름을 붙인 계획 여러 개를 나란히 저장한다.

const STORAGE_KEY = "saved-trips";

function readAll() {
  const raw = sessionStorage.getItem(STORAGE_KEY);

  if (!raw) {
    return [];
  }

  try {
    return JSON.parse(raw);
  } catch {
    return [];
  }
}

function writeAll(trips) {
  sessionStorage.setItem(STORAGE_KEY, JSON.stringify(trips));
}

function generateId() {
  if (typeof crypto !== "undefined" && crypto.randomUUID) {
    return crypto.randomUUID();
  }

  return `trip-${Date.now()}-${Math.random().toString(36).slice(2, 8)}`;
}

export function getSavedTrips() {
  return readAll().sort(
    (a, b) => new Date(b.savedAt) - new Date(a.savedAt)
  );
}

export function getSavedTrip(id) {
  return readAll().find((trip) => trip.id === id) || null;
}

function isTitleTaken(trips, title, excludeId = null) {
  return trips.some(
    (trip) => trip.id !== excludeId && trip.title === title
  );
}

export function saveTrip(title, items) {
  const trimmedTitle = title.trim();
  const trips = readAll();

  if (isTitleTaken(trips, trimmedTitle)) {
    throw new Error("이미 사용 중인 이름이에요.");
  }

  const trip = {
    id: generateId(),
    title: trimmedTitle,
    items,
    savedAt: new Date().toISOString(),
  };

  trips.push(trip);
  writeAll(trips);

  return trip;
}

export function updateTrip(id, updates) {
  const trips = readAll();
  const nextUpdates = { ...updates };

  if (nextUpdates.title != null) {
    nextUpdates.title = nextUpdates.title.trim();

    if (isTitleTaken(trips, nextUpdates.title, id)) {
      throw new Error("이미 사용 중인 이름이에요.");
    }
  }

  const nextTrips = trips.map((trip) =>
    trip.id === id ? { ...trip, ...nextUpdates } : trip
  );

  writeAll(nextTrips);

  return nextTrips.find((trip) => trip.id === id) || null;
}

export function deleteTrip(id) {
  writeAll(readAll().filter((trip) => trip.id !== id));
}
