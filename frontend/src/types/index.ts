export interface User {
  id: number
  username: string
  email: string
  created_at: string
}

export interface WordPair {
  id: number
  english: string
  chinese: string
}

export interface Vocabulary {
  id: number
  name: string
  user_id: number
  created_at: string
  is_public: boolean
  word_count: number
  words?: WordPair[]
}

export interface GameScore {
  id: number
  user_id: number
  username: string
  score: number
  max_combo: number
  steps_used: number
  vocabulary_name: string
  created_at: string
}

export interface LeaderboardItem {
  rank: number
  username: string
  vocabulary_name: string
  score: number
  max_combo: number
  steps_used: number
  created_at: string
}

export interface Card {
  id: number
  pairId: number
  content: string
  type: 'english' | 'chinese'
  isFlipped: boolean
  isMatched: boolean
}

export interface GameState {
  cards: Card[]
  flippedCards: number[]
  matchedPairs: number
  score: number
  steps: number
  maxSteps: number
  combo: number
  maxCombo: number
  isPlaying: boolean
  gameOver: boolean
  currentVocabulary: Vocabulary | null
}
