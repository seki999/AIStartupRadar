import { describe, expect, it } from 'vitest'
import { buildQuery, formatDuration } from './utils'

describe('buildQuery', () => {
  it('omits empty filters and encodes values', () => {
    expect(buildQuery({ keyword: 'AI SaaS', category: '', page: 2 })).toBe('?keyword=AI+SaaS&page=2')
  })
})

describe('formatDuration', () => {
  it('formats seconds and minutes', () => {
    expect(formatDuration(12.34)).toBe('12.3 秒')
    expect(formatDuration(75)).toBe('1 分 15 秒')
  })
})
