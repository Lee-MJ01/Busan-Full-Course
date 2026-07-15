const STORAGE_PREFIX = "travel-plan:";


function getStorageKey(planName) {
  return `${STORAGE_PREFIX}${planName}`;
}


export function createPlan(planName) {
  const name = planName.trim();

  if (!name) {
    throw new Error("여행 계획 이름이 필요합니다.");
  }

  const key = getStorageKey(name);

  if (sessionStorage.getItem(key)) {
    throw new Error("같은 이름의 여행 계획이 이미 있습니다.");
  }

  const plan = {
    name,
    createdAt: new Date().toISOString(),
    updatedAt: new Date().toISOString(),
    items: [],
  };

  sessionStorage.setItem(
    key,
    JSON.stringify(plan)
  );

  return plan;
}


export function getPlan(planName) {
  const key = getStorageKey(planName);
  const storedPlan = sessionStorage.getItem(key);

  if (!storedPlan) {
    return null;
  }

  return JSON.parse(storedPlan);
}


export function savePlan(plan) {
  const updatedPlan = {
    ...plan,
    updatedAt: new Date().toISOString(),
  };

  sessionStorage.setItem(
    getStorageKey(plan.name),
    JSON.stringify(updatedPlan)
  );

  return updatedPlan;
}


export function addPlaceToPlan(planName, place) {
  const plan = getPlan(planName);

  if (!plan) {
    throw new Error("여행 계획을 찾을 수 없습니다.");
  }

  const duplicated = plan.items.some(
    (item) => item.contentId === place.content_id
  );

  if (duplicated) {
    throw new Error("이미 일정에 추가된 장소입니다.");
  }

  const newItem = {
    contentId: place.content_id,
    title: place.title,
    category: place.category,
    contentTypeId: place.content_type_id,
    contentTypeName: place.content_type_name,
    district: place.district,
    address: place.address,
    latitude: place.latitude,
    longitude: place.longitude,
    thumbnailUrl: place.thumbnail_url,
    eventStartDate: place.event_start_date,
    eventEndDate: place.event_end_date,

    visitOrder: plan.items.length + 1,
    stayMinutes: 60,
    memo: "",
  };

  plan.items.push(newItem);

  return savePlan(plan);
}


export function replacePlanItems(planName, items, linkedTripId = undefined) {
  const plan = getPlan(planName) || createPlan(planName);

  // 챗봇이 만든 일정은 같은 장소가 다른 날짜에 중복 추천될 수 있어(같은 content_id),
  // 여기서 한 번 걸러주지 않으면 카카오 길찾기 API가 중복 경유지로 요청 자체를 거부한다.
  const seen = new Set();
  const deduped = items.filter((item) => {
    const key = item.contentId;
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });

  plan.items = deduped.map((item, index) => ({
    ...item,
    visitOrder: index + 1,
  }));

  if (linkedTripId !== undefined) {
    plan.linkedTripId = linkedTripId;
  }

  return savePlan(plan);
}


export function setLinkedTripId(planName, linkedTripId) {
  const plan = getPlan(planName) || createPlan(planName);

  plan.linkedTripId = linkedTripId;

  return savePlan(plan);
}


export function removePlaceFromPlan(
  planName,
  contentId
) {
  const plan = getPlan(planName);

  if (!plan) {
    throw new Error("여행 계획을 찾을 수 없습니다.");
  }

  plan.items = plan.items
    .filter((item) => item.contentId !== contentId)
    .map((item, index) => ({
      ...item,
      visitOrder: index + 1,
    }));

  return savePlan(plan);
}


export function updatePlanItem(
  planName,
  contentId,
  updates
) {
  const plan = getPlan(planName);

  if (!plan) {
    throw new Error("여행 계획을 찾을 수 없습니다.");
  }

  plan.items = plan.items.map((item) => {
    if (item.contentId !== contentId) {
      return item;
    }

    return {
      ...item,
      ...updates,
      contentId: item.contentId,
    };
  });

  return savePlan(plan);
}


export function reorderPlanItems(
  planName,
  reorderedItems
) {
  const plan = getPlan(planName);

  if (!plan) {
    throw new Error("여행 계획을 찾을 수 없습니다.");
  }

  plan.items = reorderedItems.map(
    (item, index) => ({
      ...item,
      visitOrder: index + 1,
    })
  );

  return savePlan(plan);
}


export function deletePlan(planName) {
  sessionStorage.removeItem(
    getStorageKey(planName)
  );
}


export function getAllPlans() {
  const plans = [];

  for (let index = 0; index < sessionStorage.length; index += 1) {
    const key = sessionStorage.key(index);

    if (!key || !key.startsWith(STORAGE_PREFIX)) {
      continue;
    }

    const value = sessionStorage.getItem(key);

    if (value) {
      plans.push(JSON.parse(value));
    }
  }

  return plans;
}