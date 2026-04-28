import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import type { Card, Vocabulary, WordPair, GameState } from '@/types'

function shuffleArray<T>(array: T[]): T[] {
  const shuffled = [...array]
  for (let i = shuffled.length - 1; i > 0; i--) {
    const j = Math.floor(Math.random() * (i + 1))
    ;[shuffled[i], shuffled[j]] = [shuffled[j], shuffled[i]]
  }
  return shuffled
}

export const useGameStore = defineStore('game', () => {
  const cards = ref<Card[]>([])
  const flippedCards = ref<number[]>([])
  const matchedPairs = ref(0)
  const score = ref(0)
  const steps = ref(0)
  const maxSteps = ref(60)
  const combo = ref(0)
  const maxCombo = ref(0)
  const isPlaying = ref(false)
  const gameOver = ref(false)
  const currentVocabulary = ref<Vocabulary | null>(null)
  const isChecking = ref(false)
  const lockBoard = ref(false)

  const totalPairs = computed(() => cards.value.length / 2)
  const remainingPairs = computed(() => totalPairs.value - matchedPairs.value)
  const remainingSteps = computed(() => maxSteps.value - steps.value)
  const isGameFinished = computed(() => matchedPairs.value === totalPairs.value)
  const isGameOver = computed(() => steps.value >= maxSteps.value && !isGameFinished.value)

  function initGame(vocabulary: Vocabulary, stepsLimit: number = 60) {
    currentVocabulary.value = vocabulary
    maxSteps.value = stepsLimit
    
    if (!vocabulary.words || vocabulary.words.length < 9) {
      throw new Error('Vocabulary must have at least 9 word pairs')
    }
    
    const selectedWords = shuffleArray(vocabulary.words).slice(0, 18)
    
    const gameCards: Card[] = []
    let cardId = 0
    
    selectedWords.forEach((word: WordPair, index: number) => {
      gameCards.push({
        id: cardId++,
        pairId: index,
        content: word.english,
        type: 'english',
        isFlipped: false,
        isMatched: false
      })
      
      gameCards.push({
        id: cardId++,
        pairId: index,
        content: word.chinese,
        type: 'chinese',
        isFlipped: false,
        isMatched: false
      })
    })
    
    cards.value = shuffleArray(gameCards)
    flippedCards.value = []
    matchedPairs.value = 0
    score.value = 0
    steps.value = 0
    combo.value = 0
    maxCombo.value = 0
    isPlaying.value = true
    gameOver.value = false
    isChecking.value = false
    lockBoard.value = false
  }

  async function flipCard(cardId: number) {
    if (!isPlaying.value || gameOver.value || lockBoard.value) return
    
    const card = cards.value.find(c => c.id === cardId)
    if (!card || card.isFlipped || card.isMatched) return
    if (flippedCards.value.length >= 2) return
    
    if (flippedCards.value.includes(cardId)) {
      return
    }
    
    lockBoard.value = true
    
    card.isFlipped = true
    flippedCards.value.push(cardId)
    
    await new Promise(resolve => setTimeout(resolve, 600))
    
    if (flippedCards.value.length === 2) {
      steps.value++
      await checkMatch()
    } else {
      lockBoard.value = false
    }
  }

  async function checkMatch() {
    isChecking.value = true
    const [id1, id2] = flippedCards.value
    const card1 = cards.value.find(c => c.id === id1)
    const card2 = cards.value.find(c => c.id === id2)
    
    if (!card1 || !card2) {
      isChecking.value = false
      lockBoard.value = false
      return
    }
    
    if (id1 === id2) {
      card1.isFlipped = false
      flippedCards.value = []
      isChecking.value = false
      lockBoard.value = false
      return
    }
    
    if (card1.pairId === card2.pairId && card1.type !== card2.type) {
      card1.isMatched = true
      card2.isMatched = true
      matchedPairs.value++
      combo.value++
      if (combo.value > maxCombo.value) {
        maxCombo.value = combo.value
      }
      
      const baseScore = 100
      const comboBonus = (combo.value - 1) * 20
      const stepsBonus = Math.max(0, maxSteps.value - steps.value)
      
      score.value += baseScore + comboBonus + stepsBonus
      
      flippedCards.value = []
      
      if (isGameFinished.value) {
        isPlaying.value = false
        gameOver.value = true
      }
    } else {
      combo.value = 0
      
      await new Promise(resolve => setTimeout(resolve, 1000))
      
      card1.isFlipped = false
      card2.isFlipped = false
      flippedCards.value = []
      
      if (isGameOver.value) {
        isPlaying.value = false
        gameOver.value = true
      }
    }
    
    isChecking.value = false
    lockBoard.value = false
  }

  function resetGame() {
    if (currentVocabulary.value) {
      initGame(currentVocabulary.value, maxSteps.value)
    }
  }

  function getGameResult() {
    return {
      score: score.value,
      maxCombo: maxCombo.value,
      stepsUsed: steps.value,
      vocabularyName: currentVocabulary.value?.name
    }
  }

  return {
    cards,
    flippedCards,
    matchedPairs,
    score,
    steps,
    maxSteps,
    combo,
    maxCombo,
    isPlaying,
    gameOver,
    currentVocabulary,
    isChecking,
    lockBoard,
    totalPairs,
    remainingPairs,
    remainingSteps,
    isGameFinished,
    isGameOver,
    initGame,
    flipCard,
    resetGame,
    getGameResult
  }
})
