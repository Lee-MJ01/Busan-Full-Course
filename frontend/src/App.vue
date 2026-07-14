<script setup>
import { computed, ref } from "vue";
import {
  getPlace,
  searchPlaces,
} from "./api/places.js";

import {
  addPlaceToPlan,
  createPlan,
  deletePlan,
  getAllPlans,
  getPlan,
  removePlaceFromPlan,
  updatePlanItem,
} from "./services/travelPlanStorage.js";


const keyword = ref("");
const category = ref("");
const contentTypeId = ref("");
const districtCode = ref("");

const minLat = ref("");
const maxLat = ref("");
const minLng = ref("");
const maxLng = ref("");

const limit = ref(10);
const offset = ref(0);

const places = ref([]);
const total = ref(0);
const selectedPlace = ref(null);

const loading = ref(false);
const detailLoading = ref(false);
const errorMessage = ref("");


const categories = [
  "관광지",
  "문화시설",
  "축제공연행사",
  "여행코스",
  "레포츠",
  "숙박",
  "쇼핑",
];


const contentTypes = [
  { id: 12, name: "관광지" },
  { id: 14, name: "문화시설" },
  { id: 15, name: "축제공연행사" },
  { id: 25, name: "여행코스" },
  { id: 28, name: "레포츠" },
  { id: 32, name: "숙박" },
  { id: 38, name: "쇼핑" },
];


const districts = [
  { code: "110", name: "중구" },
  { code: "140", name: "서구" },
  { code: "170", name: "동구" },
  { code: "200", name: "영도구" },
  { code: "230", name: "부산진구" },
  { code: "260", name: "동래구" },
  { code: "290", name: "남구" },
  { code: "320", name: "북구" },
  { code: "350", name: "해운대구" },
  { code: "380", name: "사하구" },
  { code: "410", name: "금정구" },
  { code: "440", name: "강서구" },
  { code: "470", name: "연제구" },
  { code: "500", name: "수영구" },
  { code: "530", name: "사상구" },
  { code: "710", name: "기장군" },
];


const currentPage = computed(() => {
  if (!limit.value) {
    return 1;
  }

  return Math.floor(offset.value / limit.value) + 1;
});


const totalPages = computed(() => {
  if (!limit.value || total.value === 0) {
    return 1;
  }

  return Math.ceil(total.value / limit.value);
});


const hasPreviousPage = computed(() => {
  return offset.value > 0;
});


const hasNextPage = computed(() => {
  return offset.value + limit.value < total.value;
});


function buildBounds() {
  const values = [
    minLat.value,
    maxLat.value,
    minLng.value,
    maxLng.value,
  ];

  const allEmpty = values.every(
    (value) => value === "" || value === null
  );

  if (allEmpty) {
    return null;
  }

  const allFilled = values.every(
    (value) => value !== "" && value !== null
  );

  if (!allFilled) {
    throw new Error(
      "지도 범위는 최소·최대 위도와 경도를 모두 입력해야 합니다."
    );
  }

  return {
    minLat: Number(minLat.value),
    maxLat: Number(maxLat.value),
    minLng: Number(minLng.value),
    maxLng: Number(maxLng.value),
  };
}

const planName = ref("부산 테스트 여행");
const currentPlan = ref(null);
const sessionMessage = ref("");


function refreshPlan() {
  currentPlan.value = getPlan(planName.value);
}


function handleCreatePlan() {
  sessionMessage.value = "";

  try {
    currentPlan.value = createPlan(planName.value);
    sessionMessage.value = "여행 계획을 생성했습니다.";
  } catch (error) {
    sessionMessage.value = error.message;
  }
}


function handleAddSelectedPlace() {
  sessionMessage.value = "";

  if (!selectedPlace.value) {
    sessionMessage.value = "먼저 장소 상세 조회를 해주세요.";
    return;
  }

  try {
    currentPlan.value = addPlaceToPlan(
      planName.value,
      selectedPlace.value
    );

    sessionMessage.value = "장소를 일정에 추가했습니다.";
  } catch (error) {
    sessionMessage.value = error.message;
  }
}


function handleRemovePlace(contentId) {
  try {
    currentPlan.value = removePlaceFromPlan(
      planName.value,
      contentId
    );

    sessionMessage.value = "장소를 삭제했습니다.";
  } catch (error) {
    sessionMessage.value = error.message;
  }
}


function handleUpdateMemo(contentId) {
  try {
    currentPlan.value = updatePlanItem(
      planName.value,
      contentId,
      {
        memo: "수정된 테스트 메모",
        stayMinutes: 90,
      }
    );

    sessionMessage.value = "메모와 체류 시간을 수정했습니다.";
  } catch (error) {
    sessionMessage.value = error.message;
  }
}


function handleDeletePlan() {
  deletePlan(planName.value);
  currentPlan.value = null;
  sessionMessage.value = "여행 계획을 삭제했습니다.";
}


function handleShowAllPlans() {
  console.log("전체 세션 여행 계획:", getAllPlans());
  sessionMessage.value = "전체 계획을 Console에 출력했습니다.";
}


async function handleSearch(resetOffset = true) {
  loading.value = true;
  errorMessage.value = "";
  selectedPlace.value = null;

  if (resetOffset) {
    offset.value = 0;
  }

  try {
    const bounds = buildBounds();

    const result = await searchPlaces({
      keyword: keyword.value,
      category: category.value,
      contentTypeId:
        contentTypeId.value === ""
          ? null
          : Number(contentTypeId.value),
      districtCode: districtCode.value,
      bounds,
      limit: Number(limit.value),
      offset: Number(offset.value),
    });

    total.value = result.total;
    places.value = result.items;
  } catch (error) {
    console.error(error);
    errorMessage.value = error.message;
    places.value = [];
    total.value = 0;
  } finally {
    loading.value = false;
  }
}


async function handleDetail(contentId) {
  detailLoading.value = true;
  errorMessage.value = "";

  try {
    selectedPlace.value = await getPlace(contentId);
  } catch (error) {
    console.error(error);
    errorMessage.value = error.message;
  } finally {
    detailLoading.value = false;
  }
}


async function goPreviousPage() {
  if (!hasPreviousPage.value) {
    return;
  }

  offset.value = Math.max(
    0,
    offset.value - Number(limit.value)
  );

  await handleSearch(false);
}


async function goNextPage() {
  if (!hasNextPage.value) {
    return;
  }

  offset.value += Number(limit.value);

  await handleSearch(false);
}


async function testHaeundaeLodging() {
  keyword.value = "해운대";
  category.value = "숙박";
  contentTypeId.value = "32";
  districtCode.value = "350";

  minLat.value = "";
  maxLat.value = "";
  minLng.value = "";
  maxLng.value = "";

  await handleSearch();
}


async function testMapBounds() {
  keyword.value = "";
  category.value = "";
  contentTypeId.value = "";
  districtCode.value = "";

  minLat.value = "35.10";
  maxLat.value = "35.20";
  minLng.value = "129.00";
  maxLng.value = "129.20";

  await handleSearch();
}


function resetFilters() {
  keyword.value = "";
  category.value = "";
  contentTypeId.value = "";
  districtCode.value = "";

  minLat.value = "";
  maxLat.value = "";
  minLng.value = "";
  maxLng.value = "";

  limit.value = 10;
  offset.value = 0;

  places.value = [];
  total.value = 0;
  selectedPlace.value = null;
  errorMessage.value = "";
}
</script>


<template>
  <main class="container">
    <h1>부산 관광 장소 API 통합 테스트</h1>

    <section class="panel">
      <h2>검색 조건</h2>

      <form @submit.prevent="handleSearch()">
        <div class="form-grid">
          <label>
            검색어
            <input
              v-model="keyword"
              type="text"
              placeholder="장소명 또는 주소"
            />
          </label>

          <label>
            카테고리
            <select v-model="category">
              <option value="">전체</option>

              <option
                v-for="item in categories"
                :key="item"
                :value="item"
              >
                {{ item }}
              </option>
            </select>
          </label>

          <label>
            콘텐츠 유형
            <select v-model="contentTypeId">
              <option value="">전체</option>

              <option
                v-for="item in contentTypes"
                :key="item.id"
                :value="String(item.id)"
              >
                {{ item.id }} - {{ item.name }}
              </option>
            </select>
          </label>

          <label>
            구·군
            <select v-model="districtCode">
              <option value="">전체</option>

              <option
                v-for="district in districts"
                :key="district.code"
                :value="district.code"
              >
                {{ district.code }} - {{ district.name }}
              </option>
            </select>
          </label>

          <label>
            조회 개수
            <select v-model.number="limit">
              <option :value="5">5</option>
              <option :value="10">10</option>
              <option :value="20">20</option>
              <option :value="50">50</option>
              <option :value="100">100</option>
            </select>
          </label>
        </div>

        <h3>지도 영역 검색</h3>

        <div class="form-grid bounds-grid">
          <label>
            최소 위도
            <input
              v-model="minLat"
              type="number"
              step="any"
              placeholder="35.10"
            />
          </label>

          <label>
            최대 위도
            <input
              v-model="maxLat"
              type="number"
              step="any"
              placeholder="35.20"
            />
          </label>

          <label>
            최소 경도
            <input
              v-model="minLng"
              type="number"
              step="any"
              placeholder="129.00"
            />
          </label>

          <label>
            최대 경도
            <input
              v-model="maxLng"
              type="number"
              step="any"
              placeholder="129.20"
            />
          </label>
        </div>

        <div class="button-row">
          <button type="submit">
            검색
          </button>

          <button
            type="button"
            class="secondary"
            @click="testHaeundaeLodging"
          >
            해운대 숙박 테스트
          </button>

          <button
            type="button"
            class="secondary"
            @click="testMapBounds"
          >
            지도 범위 테스트
          </button>

          <button
            type="button"
            class="danger"
            @click="resetFilters"
          >
            초기화
          </button>
        </div>
      </form>
    </section>

    <section class="panel">
      <h2>sessionStorage 여행 계획 테스트</h2>

      <label>
        여행 계획 이름
        <input
          v-model="planName"
          type="text"
          placeholder="여행 계획 이름"
        />
      </label>

      <div class="button-row">
        <button type="button" @click="handleCreatePlan">
          계획 생성
        </button>

        <button type="button" @click="refreshPlan">
          계획 조회
        </button>

        <button
          type="button"
          @click="handleAddSelectedPlace"
        >
          상세 조회한 장소 추가
        </button>

        <button
          type="button"
          class="secondary"
          @click="handleShowAllPlans"
        >
          전체 계획 Console 출력
        </button>

        <button
          type="button"
          class="danger"
          @click="handleDeletePlan"
        >
          계획 삭제
        </button>
      </div>

      <p v-if="sessionMessage">
        {{ sessionMessage }}
      </p>

      <div v-if="currentPlan">
        <h3>{{ currentPlan.name }}</h3>

        <p>
          생성: {{ currentPlan.createdAt }}<br />
          수정: {{ currentPlan.updatedAt }}
        </p>

        <p>
          일정 항목 수: {{ currentPlan.items.length }}
        </p>

        <ul>
          <li
            v-for="item in currentPlan.items"
            :key="item.contentId"
            class="place-card"
          >
            <strong>
              {{ item.visitOrder }}. {{ item.title }}
            </strong>

            <p>{{ item.address }}</p>
            <p>메모: {{ item.memo || "없음" }}</p>
            <p>체류 시간: {{ item.stayMinutes }}분</p>

            <div class="button-row">
              <button
                type="button"
                @click="handleUpdateMemo(item.contentId)"
              >
                메모 수정 테스트
              </button>

              <button
                type="button"
                class="danger"
                @click="handleRemovePlace(item.contentId)"
              >
                일정에서 삭제
              </button>
            </div>
          </li>
        </ul>

        <h3>저장된 원본 데이터</h3>

        <pre>
    {{ JSON.stringify(currentPlan, null, 2) }}
        </pre>
      </div>
    </section>


    <p v-if="loading" class="status">
      데이터를 불러오는 중입니다.
    </p>

    <p v-if="errorMessage" class="error">
      {{ errorMessage }}
    </p>

    <section class="panel">
      <div class="result-header">
        <div>
          <h2>검색 결과</h2>

          <p>
            총 {{ total }}건 /
            {{ currentPage }}페이지 /
            전체 {{ totalPages }}페이지
          </p>
        </div>

        <div class="pagination">
          <button
            type="button"
            :disabled="!hasPreviousPage || loading"
            @click="goPreviousPage"
          >
            이전
          </button>

          <button
            type="button"
            :disabled="!hasNextPage || loading"
            @click="goNextPage"
          >
            다음
          </button>
        </div>
      </div>

      <p v-if="!loading && places.length === 0">
        검색 결과가 없습니다.
      </p>

      <ul class="place-list">
        <li
          v-for="place in places"
          :key="place.content_id"
          class="place-card"
        >
          <div class="place-image-wrap">
            <img
              v-if="place.thumbnail_url"
              :src="place.thumbnail_url"
              :alt="place.title"
              class="place-image"
            />

            <div v-else class="image-placeholder">
              이미지 없음
            </div>
          </div>

          <div class="place-info">
            <h3>{{ place.title }}</h3>

            <p>
              <strong>카테고리:</strong>
              {{ place.category }}
            </p>

            <p>
              <strong>콘텐츠 유형:</strong>
              {{ place.content_type_name }}
              ({{ place.content_type_id }})
            </p>

            <p>
              <strong>구·군:</strong>
              {{ place.district ?? "지역 정보 없음" }}
            </p>

            <p>
              <strong>주소:</strong>
              {{ place.address ?? "주소 정보 없음" }}
            </p>

            <p>
              <strong>좌표:</strong>
              {{ place.latitude }},
              {{ place.longitude }}
            </p>

            <p>
              <strong>content_id:</strong>
              {{ place.content_id }}
            </p>

            <button
              type="button"
              @click="handleDetail(place.content_id)"
            >
              상세 조회
            </button>
          </div>
        </li>
      </ul>
    </section>

    <section
      v-if="detailLoading || selectedPlace"
      class="panel detail-panel"
    >
      <h2>상세 조회 결과</h2>

      <p v-if="detailLoading">
        상세 데이터를 불러오는 중입니다.
      </p>

      <template v-else-if="selectedPlace">
        <dl class="detail-list">
          <div>
            <dt>이름</dt>
            <dd>{{ selectedPlace.title }}</dd>
          </div>

          <div>
            <dt>카테고리</dt>
            <dd>{{ selectedPlace.category }}</dd>
          </div>

          <div>
            <dt>주소</dt>
            <dd>
              {{ selectedPlace.address ?? "정보 없음" }}
            </dd>
          </div>

          <div>
            <dt>전화번호</dt>
            <dd>
              {{ selectedPlace.telephone ?? "정보 없음" }}
            </dd>
          </div>

          <div>
            <dt>우편번호</dt>
            <dd>
              {{ selectedPlace.zipcode ?? "정보 없음" }}
            </dd>
          </div>

          <div>
            <dt>위도</dt>
            <dd>{{ selectedPlace.latitude }}</dd>
          </div>

          <div>
            <dt>경도</dt>
            <dd>{{ selectedPlace.longitude }}</dd>
          </div>

          <div>
            <dt>기존 대분류</dt>
            <dd>
              {{ selectedPlace.category1_name ?? "정보 없음" }}
              <span v-if="selectedPlace.category1_code">
                ({{ selectedPlace.category1_code }})
              </span>
            </dd>
          </div>

          <div>
            <dt>분류체계</dt>
            <dd>
              {{ selectedPlace.class_system1 ?? "-" }}
              /
              {{ selectedPlace.class_system2 ?? "-" }}
              /
              {{ selectedPlace.class_system3 ?? "-" }}
            </dd>
          </div>
        </dl>

        <h3>원본 JSON 응답</h3>

        <pre>
{{ JSON.stringify(selectedPlace, null, 2) }}
        </pre>
      </template>
    </section>
  </main>
</template>


<style scoped>
:global(*) {
  box-sizing: border-box;
}

:global(body) {
  margin: 0;
  background: #f5f6f8;
  color: #222;
  font-family: Arial, sans-serif;
}

button,
input,
select {
  font: inherit;
}

.container {
  width: min(1100px, calc(100% - 32px));
  margin: 32px auto;
}

.panel {
  margin-bottom: 24px;
  padding: 24px;
  background: white;
  border: 1px solid #ddd;
  border-radius: 12px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(
    auto-fit,
    minmax(180px, 1fr)
  );
  gap: 16px;
}

.bounds-grid {
  margin-top: 12px;
}

label {
  display: flex;
  flex-direction: column;
  gap: 8px;
  font-weight: 700;
}

input,
select {
  width: 100%;
  padding: 10px 12px;
  border: 1px solid #bbb;
  border-radius: 6px;
  background: white;
}

.button-row {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 20px;
}

button {
  padding: 10px 16px;
  border: 0;
  border-radius: 6px;
  background: #222;
  color: white;
  cursor: pointer;
}

button.secondary {
  background: #536273;
}

button.danger {
  background: #a23b3b;
}

button:disabled {
  opacity: 0.45;
  cursor: not-allowed;
}

.error {
  padding: 12px;
  border: 1px solid #d66;
  border-radius: 6px;
  background: #fff0f0;
  color: #b00020;
}

.status {
  font-weight: 700;
}

.result-header {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  align-items: center;
}

.pagination {
  display: flex;
  gap: 8px;
}

.place-list {
  margin: 20px 0 0;
  padding: 0;
  list-style: none;
}

.place-card {
  display: grid;
  grid-template-columns: 180px 1fr;
  gap: 20px;
  margin-bottom: 16px;
  padding: 16px;
  border: 1px solid #ddd;
  border-radius: 10px;
}

.place-image-wrap {
  width: 180px;
  height: 140px;
}

.place-image,
.image-placeholder {
  width: 100%;
  height: 100%;
  border-radius: 8px;
}

.place-image {
  object-fit: cover;
}

.image-placeholder {
  display: grid;
  place-items: center;
  background: #eee;
  color: #666;
}

.place-info h3 {
  margin-top: 0;
}

.place-info p {
  margin: 6px 0;
}

.detail-list {
  display: grid;
  gap: 10px;
}

.detail-list > div {
  display: grid;
  grid-template-columns: 150px 1fr;
  gap: 16px;
  padding-bottom: 10px;
  border-bottom: 1px solid #eee;
}

dt {
  font-weight: 700;
}

dd {
  margin: 0;
}

pre {
  overflow-x: auto;
  padding: 16px;
  background: #f2f2f2;
  border-radius: 8px;
  white-space: pre-wrap;
  word-break: break-word;
}

@media (max-width: 700px) {
  .place-card {
    grid-template-columns: 1fr;
  }

  .place-image-wrap {
    width: 100%;
    height: 200px;
  }

  .result-header {
    align-items: flex-start;
    flex-direction: column;
  }

  .detail-list > div {
    grid-template-columns: 1fr;
    gap: 4px;
  }
}
</style>