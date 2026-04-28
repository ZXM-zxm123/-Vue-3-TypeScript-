import type { WordPair } from '@/types'

export const defaultVocabulary = {
  id: 0,
  name: 'Default Vocabulary',
  user_id: 0,
  created_at: '',
  is_public: true,
  word_count: 18,
  words: [
    { id: 1, english: 'apple', chinese: '苹果' },
    { id: 2, english: 'banana', chinese: '香蕉' },
    { id: 3, english: 'cat', chinese: '猫' },
    { id: 4, english: 'dog', chinese: '狗' },
    { id: 5, english: 'elephant', chinese: '大象' },
    { id: 6, english: 'fish', chinese: '鱼' },
    { id: 7, english: 'grape', chinese: '葡萄' },
    { id: 8, english: 'house', chinese: '房子' },
    { id: 9, english: 'ice', chinese: '冰' },
    { id: 10, english: 'juice', chinese: '果汁' },
    { id: 11, english: 'kite', chinese: '风筝' },
    { id: 12, english: 'lion', chinese: '狮子' },
    { id: 13, english: 'moon', chinese: '月亮' },
    { id: 14, english: 'nest', chinese: '鸟巢' },
    { id: 15, english: 'orange', chinese: '橙子' },
    { id: 16, english: 'panda', chinese: '熊猫' },
    { id: 17, english: 'queen', chinese: '女王' },
    { id: 18, english: 'rain', chinese: '雨' }
  ] as WordPair[]
}
