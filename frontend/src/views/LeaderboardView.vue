<template>
  <div class="leaderboard-view">
    <div class="card-container">
      <h2 class="text-center mb-4">🏆 排行榜</h2>

      <div class="filter-section mb-4">
        <div class="form-group">
          <label for="vocab-filter">按词库筛选</label>
          <select
            id="vocab-filter"
            v-model="selectedVocabName"
            @change="loadLeaderboard"
          >
            <option value="">全部词库</option>
            <option
              v-for="name in vocabularyNames"
              :key="name"
              :value="name"
            >
              {{ name }}
            </option>
          </select>
        </div>
      </div>

      <div v-if="loading" class="text-center py-4">
        <p>加载中...</p>
      </div>

      <div v-else-if="leaderboard.length === 0" class="text-center py-4">
        <p class="text-muted">暂无排行榜数据</p>
        <p class="text-muted">快来创造第一个记录吧！</p>
      </div>

      <div v-else class="leaderboard-table">
        <table class="table">
          <thead>
            <tr>
              <th>排名</th>
              <th>玩家</th>
              <th>词库</th>
              <th>得分</th>
              <th>最高连击</th>
              <th>使用步数</th>
            </tr>
          </thead>
          <tbody>
            <tr
              v-for="item in leaderboard"
              :key="`${item.rank}-${item.username}`"
              :class="{
                'rank-1': item.rank === 1,
                'rank-2': item.rank === 2,
                'rank-3': item.rank === 3
              }"
            >
              <td>
                <span v-if="item.rank === 1" class="badge badge-gold">🥇</span>
                <span v-else-if="item.rank === 2" class="badge badge-silver">🥈</span>
                <span v-else-if="item.rank === 3" class="badge badge-bronze">🥉</span>
                <span v-else>{{ item.rank }}</span>
              </td>
              <td>
                <strong>{{ item.username }}</strong>
              </td>
              <td>{{ item.vocabulary_name || '未知' }}</td>
              <td class="score-cell">{{ item.score }}</td>
              <td>x{{ item.max_combo }}</td>
              <td>{{ item.steps_used }}</td>
            </tr>
          </tbody>
        </table>
      </div>

      <div v-if="totalPages > 1" class="pagination-controls mt-4">
        <button
          class="btn btn-secondary btn-sm"
          :disabled="page === 1"
          @click="page = Math.max(1, page - 1); loadLeaderboard()"
        >
          上一页
        </button>
        <span class="page-info">
          第 {{ page }} / {{ totalPages }} 页，共 {{ total }} 条记录
        </span>
        <button
          class="btn btn-secondary btn-sm"
          :disabled="page >= totalPages"
          @click="page = Math.min(totalPages, page + 1); loadLeaderboard()"
        >
          下一页
        </button>
      </div>
    </div>

    <div v-if="userStore.isLoggedIn" class="card-container mt-4">
      <h2 class="text-center mb-3">我的最佳成绩</h2>

      <div v-if="loadingMyScores" class="text-center py-4">
        <p>加载中...</p>
      </div>

      <div v-else-if="myBestScores.length === 0" class="text-center py-4">
        <p class="text-muted">你还没有游戏记录</p>
        <button class="btn btn-primary mt-2" @click="goToGame">
          开始游戏
        </button>
      </div>

      <div v-else class="my-scores-list">
        <table class="table">
          <thead>
            <tr>
              <th>词库</th>
              <th>最佳得分</th>
              <th>最佳连击</th>
              <th>游戏次数</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="score in myBestScores" :key="score.vocabulary_name">
              <td>{{ score.vocabulary_name || '未知' }}</td>
              <td class="score-cell">{{ score.best_score }}</td>
              <td>x{{ score.best_combo }}</td>
              <td>{{ score.games_played }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRouter } from 'vue-router'
import { gameApi, vocabularyApi } from '@/api'
import { useUserStore } from '@/stores/user'
import type { LeaderboardItem } from '@/types'

const router = useRouter()
const userStore = useUserStore()

const loading = ref(false)
const loadingMyScores = ref(false)
const leaderboard = ref<LeaderboardItem[]>([])
const myBestScores = ref<Array<{
  vocabulary_name: string
  best_score: number
  best_combo: number
  games_played: number
}>>([])
const vocabularyNames = ref<string[]>([])
const selectedVocabName = ref('')
const page = ref(1)
const perPage = ref(20)
const total = ref(0)
const totalPages = ref(0)

async function loadLeaderboard() {
  loading.value = true
  try {
    const response = await gameApi.getLeaderboard(
      page.value,
      perPage.value,
      selectedVocabName.value || undefined
    )
    leaderboard.value = response.leaderboard
    total.value = response.total
    totalPages.value = response.pages
  } catch (error) {
    console.error('Failed to load leaderboard:', error)
  } finally {
    loading.value = false
  }
}

async function loadMyScores() {
  if (!userStore.isLoggedIn) return

  loadingMyScores.value = true
  try {
    const response = await gameApi.getMyBestScores()
    myBestScores.value = response.best_scores
  } catch (error) {
    console.error('Failed to load my scores:', error)
  } finally {
    loadingMyScores.value = false
  }
}

async function loadVocabularyNames() {
  try {
    const response = await vocabularyApi.getVocabularies()
    vocabularyNames.value = response.vocabularies
      .map(v => v.name)
      .filter((name, index, arr) => arr.indexOf(name) === index)
  } catch (error) {
    console.error('Failed to load vocabularies:', error)
  }
}

function goToGame() {
  router.push('/')
}

watch(selectedVocabName, () => {
  page.value = 1
  loadLeaderboard()
})

onMounted(() => {
  loadLeaderboard()
  loadVocabularyNames()
  if (userStore.isLoggedIn) {
    loadMyScores()
  }
})
</script>

<style scoped>
.leaderboard-view {
  max-width: 900px;
  margin: 0 auto;
}

.filter-section {
  max-width: 300px;
}

.text-muted {
  color: #666;
}

.leaderboard-table {
  overflow-x: auto;
}

.score-cell {
  font-weight: bold;
  color: #667eea;
}

.rank-1 {
  background: linear-gradient(90deg, rgba(241, 196, 15, 0.1), transparent);
}

.rank-2 {
  background: linear-gradient(90deg, rgba(189, 195, 199, 0.1), transparent);
}

.rank-3 {
  background: linear-gradient(90deg, rgba(205, 127, 50, 0.1), transparent);
}

.pagination-controls {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 1rem;
  flex-wrap: wrap;
}

.page-info {
  color: #666;
  font-size: 0.875rem;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
}

.my-scores-list {
  overflow-x: auto;
}
</style>
