<template>
  <div class="game-view">
    <div v-if="!gameStore.isPlaying && !gameStore.gameOver" class="card-container text-center">
      <h2 class="mb-3">准备开始</h2>
      <p class="mb-4 text-muted">请先选择词库开始游戏</p>
      <button class="btn btn-primary" @click="goToHome">返回首页</button>
    </div>

    <div v-else>
      <div class="stats-bar">
        <div class="stat-item">
          <div class="label">得分</div>
          <div class="value">{{ gameStore.score }}</div>
        </div>
        <div class="stat-item" :class="{ warning: gameStore.remainingSteps <= 10 }">
          <div class="label">剩余步数</div>
          <div class="value">{{ gameStore.remainingSteps }}</div>
        </div>
        <div class="stat-item">
          <div class="label">已配对</div>
          <div class="value">{{ gameStore.matchedPairs }} / {{ gameStore.totalPairs }}</div>
        </div>
        <div class="stat-item" v-if="gameStore.combo > 0">
          <div class="label">连击</div>
          <div class="value">x{{ gameStore.combo }}</div>
        </div>
      </div>

      <div class="current-vocab text-center mb-2">
        <span class="vocab-name">{{ gameStore.currentVocabulary?.name }}</span>
      </div>

      <div class="game-board">
        <div
          v-for="card in gameStore.cards"
          :key="card.id"
          class="game-card"
          :class="{
            flipped: card.isFlipped,
            matched: card.isMatched
          }"
          @click="gameStore.flipCard(card.id)"
        >
          <div class="game-card-inner">
            <div class="game-card-front">?</div>
            <div class="game-card-back" :class="card.type">
              {{ card.content }}
            </div>
          </div>
        </div>
      </div>

      <div class="game-controls text-center mt-4">
        <button class="btn btn-secondary" @click="gameStore.resetGame">重新开始</button>
        <button class="btn btn-secondary ml-2" @click="goToHome">选择词库</button>
      </div>
    </div>

    <div v-if="showGameOver && gameStore.gameOver" class="modal-overlay" @click.self="closeModal">
      <div class="modal-content">
        <div class="text-center">
          <div v-if="gameStore.isGameFinished" class="game-result success">
            <h2 class="mb-3">🎉 恭喜获胜！</h2>
            <div class="result-stats">
              <div class="result-item">
                <span class="result-label">最终得分</span>
                <span class="result-value">{{ gameStore.score }}</span>
              </div>
              <div class="result-item">
                <span class="result-label">最高连击</span>
                <span class="result-value">x{{ gameStore.maxCombo }}</span>
              </div>
              <div class="result-item">
                <span class="result-label">使用步数</span>
                <span class="result-value">{{ gameStore.steps }}</span>
              </div>
            </div>
          </div>
          <div v-else class="game-result fail">
            <h2 class="mb-3">😔 游戏结束</h2>
            <p class="text-muted mb-3">步数已用完，请再试一次！</p>
          </div>

          <div v-if="uploading" class="mb-3">
            <p>正在上传成绩...</p>
          </div>
          <div v-else-if="uploadError" class="mb-3 text-error">
            <p>{{ uploadError }}</p>
          </div>

          <div class="modal-actions">
            <button class="btn btn-primary" @click="playAgain">再玩一次</button>
            <button class="btn btn-secondary ml-2" @click="goToLeaderboard">查看排行榜</button>
            <button class="btn btn-secondary ml-2" @click="closeModal">关闭</button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useGameStore } from '@/stores/game'
import { useUserStore } from '@/stores/user'
import { vocabularyApi, gameApi } from '@/api'
import { defaultVocabulary } from '@/data/defaultVocabulary'
import type { Vocabulary } from '@/types'

const router = useRouter()
const route = useRoute()
const gameStore = useGameStore()
const userStore = useUserStore()

const showGameOver = ref(false)
const uploading = ref(false)
const uploadError = ref('')

async function initGame() {
  const vocabId = route.query.vocabId
  const steps = route.query.steps ? parseInt(route.query.steps as string) : 60

  let vocabulary: Vocabulary | null = null

  if (vocabId) {
    try {
      const response = await vocabularyApi.getVocabulary(parseInt(vocabId as string))
      vocabulary = response.vocabulary
    } catch {
      vocabulary = defaultVocabulary as Vocabulary
    }
  } else {
    vocabulary = defaultVocabulary as Vocabulary
  }

  if (vocabulary) {
    gameStore.initGame(vocabulary, steps)
  }
}

function goToHome() {
  router.push('/')
}

function goToLeaderboard() {
  closeModal()
  router.push('/leaderboard')
}

function playAgain() {
  closeModal()
  gameStore.resetGame()
}

function closeModal() {
  showGameOver.value = false
}

async function uploadScore() {
  if (!userStore.isLoggedIn) return

  const result = gameStore.getGameResult()
  
  uploading.value = true
  uploadError.value = ''

  try {
    await gameApi.submitScore({
      score: result.score,
      max_combo: result.maxCombo,
      steps_used: result.stepsUsed,
      vocabulary_name: result.vocabularyName
    })
  } catch (error: any) {
    uploadError.value = error.response?.data?.error || '上传失败'
  } finally {
    uploading.value = false
  }
}

watch(
  () => gameStore.gameOver,
  (newValue) => {
    if (newValue) {
      showGameOver.value = true
      if (gameStore.isGameFinished && userStore.isLoggedIn) {
        uploadScore()
      }
    }
  }
)

onMounted(() => {
  initGame()
})
</script>

<style scoped>
.game-view {
  max-width: 700px;
  margin: 0 auto;
}

.current-vocab {
  margin-bottom: 1rem;
}

.vocab-name {
  background: rgba(255, 255, 255, 0.9);
  padding: 0.5rem 1.5rem;
  border-radius: 20px;
  color: #667eea;
  font-weight: 600;
  font-size: 0.9rem;
}

.game-result.success h2 {
  color: #2ecc71;
}

.game-result.fail h2 {
  color: #e74c3c;
}

.result-stats {
  display: flex;
  justify-content: center;
  gap: 2rem;
  margin: 2rem 0;
}

.result-item {
  text-align: center;
}

.result-label {
  display: block;
  color: #666;
  font-size: 0.875rem;
  margin-bottom: 0.25rem;
}

.result-value {
  display: block;
  font-size: 2rem;
  font-weight: bold;
  color: #667eea;
}

.text-error {
  color: #e74c3c;
}

.modal-actions {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.5rem;
}
</style>
