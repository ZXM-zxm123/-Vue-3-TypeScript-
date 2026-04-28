<template>
  <div class="home-view">
    <div class="hero-section">
      <h1 class="hero-title">🎮 消消乐游戏</h1>
      <p class="hero-subtitle">匹配英文单词与中文释义，挑战你的词汇量！</p>
    </div>

    <div class="card-container">
      <div class="text-center mb-3">
        <h2 class="mb-2">选择词库开始游戏</h2>
        <p class="text-muted">选择一个词库来开始你的消消乐之旅</p>
      </div>

      <div v-if="loading" class="text-center py-4">
        <p>加载中...</p>
      </div>

      <div v-else-if="vocabularies.length === 0" class="text-center py-4">
        <p>没有可用的词库</p>
      </div>

      <div v-else class="vocabulary-list">
        <div
          v-for="vocab in vocabularies"
          :key="vocab.id"
          class="vocabulary-item"
          @click="selectVocabulary(vocab)"
        >
          <div class="vocabulary-info">
            <h3 class="vocabulary-name">{{ vocab.name }}</h3>
            <p class="vocabulary-meta">
              {{ vocab.word_count }} 个单词对
              <span v-if="vocab.is_public" class="badge badge-silver">公共</span>
            </p>
          </div>
          <button class="btn btn-primary">开始游戏</button>
        </div>
      </div>

      <div class="game-settings mt-4">
        <div class="form-group">
          <label for="steps-limit">步数限制</label>
          <select
            id="steps-limit"
            v-model="selectedSteps"
            class="form-control"
          >
            <option :value="30">简单 (30 步)</option>
            <option :value="60">中等 (60 步)</option>
            <option :value="100">困难 (100 步)</option>
          </select>
        </div>
      </div>
    </div>

    <div class="card-container mt-4">
      <h2 class="text-center mb-3">游戏规则</h2>
      <div class="rules-list">
        <div class="rule-item">
          <span class="rule-number">1</span>
          <p>点击卡片翻开，寻找配对的英文单词和中文释义</p>
        </div>
        <div class="rule-item">
          <span class="rule-number">2</span>
          <p>每次只能翻开两张卡片，如果配对成功则消除</p>
        </div>
        <div class="rule-item">
          <span class="rule-number">3</span>
          <p>连续配对成功可获得连击加分</p>
        </div>
        <div class="rule-item">
          <span class="rule-number">4</span>
          <p>在步数限制内消除所有卡片即可获胜</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { vocabularyApi } from '@/api'
import { defaultVocabulary } from '@/data/defaultVocabulary'
import type { Vocabulary } from '@/types'

const router = useRouter()

const loading = ref(false)
const vocabularies = ref<Vocabulary[]>([])
const selectedSteps = ref(60)

async function loadVocabularies() {
  loading.value = true
  try {
    const response = await vocabularyApi.getVocabularies()
    vocabularies.value = response.vocabularies
  } catch {
    vocabularies.value = [defaultVocabulary as Vocabulary]
  } finally {
    loading.value = false
  }
}

function selectVocabulary(vocab: Vocabulary) {
  router.push({
    path: '/game',
    query: {
      vocabId: vocab.id.toString(),
      steps: selectedSteps.value.toString()
    }
  })
}

onMounted(() => {
  loadVocabularies()
})
</script>

<style scoped>
.home-view {
  max-width: 800px;
  margin: 0 auto;
}

.hero-section {
  text-align: center;
  margin-bottom: 3rem;
  color: white;
}

.hero-title {
  font-size: 3rem;
  margin-bottom: 1rem;
  text-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
}

.hero-subtitle {
  font-size: 1.25rem;
  opacity: 0.9;
}

.text-muted {
  color: #666;
}

.vocabulary-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.vocabulary-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 1.5rem;
  background: #f8f9fa;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.vocabulary-item:hover {
  background: #e9ecef;
  border-color: #667eea;
  transform: translateX(5px);
}

.vocabulary-name {
  font-size: 1.25rem;
  color: #333;
  margin-bottom: 0.25rem;
}

.vocabulary-meta {
  color: #666;
  font-size: 0.875rem;
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.game-settings {
  background: #f8f9fa;
  padding: 1.5rem;
  border-radius: 12px;
}

.rules-list {
  display: flex;
  flex-direction: column;
  gap: 1rem;
}

.rule-item {
  display: flex;
  align-items: flex-start;
  gap: 1rem;
}

.rule-number {
  width: 2rem;
  height: 2rem;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: bold;
  flex-shrink: 0;
}

.rule-item p {
  color: #555;
  line-height: 2;
}
</style>
