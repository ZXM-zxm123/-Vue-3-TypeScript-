<template>
  <div class="vocabularies-view">
    <div class="card-container">
      <div class="section-header">
        <h2>我的词库</h2>
        <button class="btn btn-primary" @click="showUploadModal = true">
          + 上传词库
        </button>
      </div>

      <div v-if="loading" class="text-center py-4">
        <p>加载中...</p>
      </div>

      <div v-else-if="vocabularies.length === 0" class="text-center py-4">
        <p class="text-muted mb-3">你还没有创建任何词库</p>
        <p class="text-muted">上传一个自定义词库来开始游戏吧！</p>
      </div>

      <div v-else class="vocabulary-list">
        <div
          v-for="vocab in vocabularies"
          :key="vocab.id"
          class="vocabulary-item"
        >
          <div class="vocabulary-info">
            <h3 class="vocabulary-name">{{ vocab.name }}</h3>
            <p class="vocabulary-meta">
              {{ vocab.word_count }} 个单词对
              <span v-if="vocab.is_public" class="badge badge-silver">公共</span>
              <span v-else class="badge badge-bronze">私有</span>
            </p>
          </div>
          <div class="vocabulary-actions">
            <button class="btn btn-secondary btn-sm" @click="playWithVocab(vocab)">
              玩游戏
            </button>
            <button class="btn btn-secondary btn-sm ml-2" @click="viewVocab(vocab)">
              查看
            </button>
            <button class="btn btn-secondary btn-sm ml-2" @click="deleteVocab(vocab)">
              删除
            </button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="showUploadModal" class="modal-overlay" @click.self="closeUploadModal">
      <div class="modal-content">
        <h2 class="text-center mb-3">上传词库</h2>
        <p class="text-muted text-center mb-4">
          上传一个 JSON 格式的词库文件，或者手动输入单词对
        </p>

        <div class="form-group">
          <label for="vocab-name">词库名称</label>
          <input
            id="vocab-name"
            type="text"
            v-model="newVocab.name"
            placeholder="输入词库名称"
          />
        </div>

        <div class="form-group">
          <label>上传 JSON 文件</label>
          <div
            class="file-upload-area"
            :class="{ dragover: isDragging }"
            @dragover.prevent="isDragging = true"
            @dragleave.prevent="isDragging = false"
            @drop.prevent="handleFileDrop"
            @click="triggerFileInput"
          >
            <p v-if="!selectedFile">点击或拖拽 JSON 文件到这里</p>
            <p v-else>已选择: {{ selectedFile.name }}</p>
          </div>
          <input
            ref="fileInput"
            type="file"
            accept=".json"
            style="display: none"
            @change="handleFileSelect"
          />
        </div>

        <div class="form-group">
          <label>
            <input type="checkbox" v-model="newVocab.is_public" />
            设为公共词库
          </label>
        </div>

        <div v-if="uploadError" class="form-group">
          <div class="error text-center">{{ uploadError }}</div>
        </div>

        <div class="modal-actions">
          <button
            class="btn btn-primary"
            :disabled="uploading || !canUpload"
            @click="uploadVocabulary"
          >
            {{ uploading ? '上传中...' : '上传' }}
          </button>
          <button class="btn btn-secondary ml-2" @click="closeUploadModal">取消</button>
        </div>

        <div class="json-format-info mt-4">
          <details>
            <summary>JSON 文件格式示例</summary>
            <pre><code>{
  "name": "我的词库",
  "words": [
    {"english": "apple", "chinese": "苹果"},
    {"english": "banana", "chinese": "香蕉"}
  ]
}</code></pre>
            <p class="text-muted mt-2">
              注意：词库至少需要 9 个单词对才能进行 6×6 网格游戏
            </p>
          </details>
        </div>
      </div>
    </div>

    <div v-if="showViewModal && selectedVocab" class="modal-overlay" @click.self="closeViewModal">
      <div class="modal-content">
        <h2 class="text-center mb-3">{{ selectedVocab.name }}</h2>
        <p class="text-muted text-center mb-3">{{ selectedVocab.word_count }} 个单词对</p>

        <div class="word-list">
          <table class="table">
            <thead>
              <tr>
                <th>英文</th>
                <th>中文</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="word in selectedVocab.words" :key="word.id">
                <td>{{ word.english }}</td>
                <td>{{ word.chinese }}</td>
              </tr>
            </tbody>
          </table>
        </div>

        <div class="modal-actions">
          <button class="btn btn-secondary" @click="closeViewModal">关闭</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { vocabularyApi } from '@/api'
import type { Vocabulary } from '@/types'

const router = useRouter()

const loading = ref(false)
const uploading = ref(false)
const vocabularies = ref<Vocabulary[]>([])
const showUploadModal = ref(false)
const showViewModal = ref(false)
const selectedVocab = ref<Vocabulary | null>(null)
const selectedFile = ref<File | null>(null)
const isDragging = ref(false)
const uploadError = ref('')
const fileInput = ref<HTMLInputElement | null>(null)

const newVocab = reactive({
  name: '',
  is_public: false
})

const canUpload = computed(() => {
  return (newVocab.name.trim() || selectedFile.value) && !uploading.value
})

async function loadVocabularies() {
  loading.value = true
  try {
    const response = await vocabularyApi.getVocabularies()
    vocabularies.value = response.vocabularies.filter(v => !v.is_public)
  } catch (error) {
    console.error('Failed to load vocabularies:', error)
  } finally {
    loading.value = false
  }
}

function triggerFileInput() {
  fileInput.value?.click()
}

function handleFileSelect(event: Event) {
  const target = event.target as HTMLInputElement
  const file = target.files?.[0]
  if (file) {
    selectedFile.value = file
    if (!newVocab.name.trim()) {
      newVocab.name = file.name.replace('.json', '')
    }
  }
}

function handleFileDrop(event: DragEvent) {
  isDragging.value = false
  const file = event.dataTransfer?.files?.[0]
  if (file && file.name.endsWith('.json')) {
    selectedFile.value = file
    if (!newVocab.name.trim()) {
      newVocab.name = file.name.replace('.json', '')
    }
  } else {
    uploadError.value = '请上传 JSON 格式的文件'
  }
}

async function uploadVocabulary() {
  if (!canUpload.value) return

  uploading.value = true
  uploadError.value = ''

  try {
    let response
    
    if (selectedFile.value) {
      response = await vocabularyApi.uploadVocabulary(selectedFile.value, newVocab.name.trim())
    }

    loadVocabularies()
    closeUploadModal()
  } catch (error: any) {
    uploadError.value = error.response?.data?.error || '上传失败，请重试'
  } finally {
    uploading.value = false
  }
}

function closeUploadModal() {
  showUploadModal.value = false
  selectedFile.value = null
  newVocab.name = ''
  newVocab.is_public = false
  uploadError.value = ''
}

function closeViewModal() {
  showViewModal.value = false
  selectedVocab.value = null
}

async function viewVocab(vocab: Vocabulary) {
  try {
    const response = await vocabularyApi.getVocabulary(vocab.id)
    selectedVocab.value = response.vocabulary
    showViewModal.value = true
  } catch (error) {
    console.error('Failed to load vocabulary:', error)
  }
}

function playWithVocab(vocab: Vocabulary) {
  router.push({
    path: '/game',
    query: { vocabId: vocab.id.toString() }
  })
}

async function deleteVocab(vocab: Vocabulary) {
  if (!confirm(`确定要删除词库"${vocab.name}"吗？`)) return

  try {
    await vocabularyApi.deleteVocabulary(vocab.id)
    loadVocabularies()
  } catch (error) {
    console.error('Failed to delete vocabulary:', error)
    alert('删除失败，请重试')
  }
}

onMounted(() => {
  loadVocabularies()
})
</script>

<style scoped>
.vocabularies-view {
  max-width: 800px;
  margin: 0 auto;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.5rem;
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
  flex-wrap: wrap;
  gap: 1rem;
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

.vocabulary-actions {
  display: flex;
  gap: 0.5rem;
}

.btn-sm {
  padding: 0.5rem 1rem;
  font-size: 0.875rem;
}

.word-list {
  max-height: 400px;
  overflow-y: auto;
  margin-bottom: 1.5rem;
}

.json-format-info pre {
  background: #f8f9fa;
  padding: 1rem;
  border-radius: 8px;
  overflow-x: auto;
  font-size: 0.875rem;
}

.json-format-info code {
  color: #667eea;
}

details summary {
  cursor: pointer;
  color: #667eea;
  font-weight: 600;
}

.modal-actions {
  display: flex;
  justify-content: center;
  flex-wrap: wrap;
  gap: 0.5rem;
}
</style>
