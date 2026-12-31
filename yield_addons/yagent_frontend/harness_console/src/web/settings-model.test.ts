import { expect, it } from 'vitest'
import {
  approvalMode, clampDelegation, learningActionLabel, learningOriginLabel, learningTargetLabel, mergeConfig, PERSONAL_LIMIT, personalityChoices, readPersonal, stripBlock,
  writePersonal,
} from './settings-model'

const START = '<!-- yagent:personal:start -->', END = '<!-- yagent:personal:end -->'
const souls: Record<string, string> = {
  'no block': '# Hermes\n\nYou are Hermes.\n',
  empty: '',
  'no final newline': 'You are Hermes.',
  'a block': writePersonal('You are Hermes.\n', '표로 답해줘'),
  'a block before company text': `You are Hermes.\n${START}\nold\n${END}\n회사 지침\n`,
  'a lone start marker': `You are Hermes.\n${START}\n회사 지침\n`,
  'a lone end marker': `You are Hermes.\n${END}\n회사 지침\n`,
  'markers out of order': `You are Hermes.\n${END}\n회사 지침\n${START}\n끝\n`,
  'a start marker before a block': `You are Hermes.\n${START}\n회사 지침\n${START}\nold\n${END}\n`,
  'CRLF lines': `You are Hermes.\r\n\r\n${START}\r\nold\r\n${END}\r\n회사 지침\r\n`,
}
const texts = ['', '  \n ', '표로 답해줘', '첫 줄\n\n둘째 줄', `앞 ${START} 뒤 ${END}`, `<!-- yagent:${START}personal:end --> 남는 글`, 'a'.repeat(5000)]

it.each(Object.entries(souls))('changes nothing outside the personal block of a file with %s', (_name, soul) => {
  for (const text of texts) {
    const written = writePersonal(soul, text)
    expect(stripBlock(written)).toBe(stripBlock(soul))
    expect(written.split(START).length - 1).toBe(text.trim() ? 1 : 0)
    // A second save of what the editor shows is the same file.
    expect(writePersonal(written, readPersonal(written))).toBe(written)
  }
})
it('keeps the text a stray marker is next to', () => {
  for (const name of ['a lone start marker', 'a lone end marker', 'markers out of order', 'a start marker before a block']) {
    expect(readPersonal(souls[name])).toBe(name.endsWith('before a block') ? 'old' : '')
    expect(stripBlock(souls[name])).toContain('You are Hermes.\n회사 지침')
  }
})
it('reads back what was written, as the last thing in the file', () => {
  const written = writePersonal(souls['a block before company text'], '첫 줄\r\n둘째 줄 ')
  expect(readPersonal(written)).toBe('첫 줄\n둘째 줄')
  expect(written.indexOf('회사 지침')).toBeLessThan(written.indexOf(START))
  expect(written.endsWith(END + '\n')).toBe(true)
  expect(readPersonal(writePersonal('x', 'a'.repeat(5000)))).toHaveLength(PERSONAL_LIMIT)
})
it('offers a personality set elsewhere as the current choice, and nothing extra otherwise', () => {
  expect(personalityChoices('pirate').options.at(-1)).toMatchObject({ value: 'pirate', title: '사용자 지정 (pirate)' })
  expect(personalityChoices('Concise').current).toBe('concise')
  expect(personalityChoices('none').current).toBe('')
  expect(personalityChoices(undefined).options.map(option => option.value)).toEqual(['', 'concise', 'technical', 'teacher', 'helpful'])
})
it('reads approval modes as Hermes does', () => {
  expect(['off', false, 'smart', 'manual', 'auto'].map(approvalMode)).toEqual(['off', 'off', 'smart', 'manual', 'manual'])
})
it('keeps the delegation count between 1 and 5', () => {
  expect([0, 1, 5, 10].map(clampDelegation)).toEqual([1, 1, 5, 5])
})
it('merges a patch without touching its siblings, and replaces lists', () => {
  const config = { display: { personality: 'concise', show_reasoning: true }, list: [1, 2] }
  expect(mergeConfig(config, { display: { show_reasoning: false }, list: [3] }))
    .toEqual({ display: { personality: 'concise', show_reasoning: false }, list: [3] })
  expect(config.display.show_reasoning).toBe(true)
})
it('names every staged action, and shows an unknown one as it is', () => {
  expect(['create', 'edit', 'patch', 'delete', 'write_file', 'remove_file', 'batch', 'rename'].map(action => learningActionLabel('skills', action)))
    .toEqual(['생성', '전체 수정', '부분 수정', '삭제', '파일 추가·수정', '파일 삭제', '여러 변경', 'rename'])
  expect(['add', 'patch', 'replace', 'remove', 'batch', 'merge'].map(action => learningActionLabel('memory', action)))
    .toEqual(['추가', '수정', '교체', '삭제', '여러 변경', 'merge'])
  expect(['background_review', 'foreground', 'cron'].map(learningOriginLabel)).toEqual(['자동 제안', '대화 중 요청', 'cron'])
})
it('names the memory stores but not a skill that is called like one', () => {
  expect(['memory', 'user', 'other'].map(target => learningTargetLabel({ subsystem: 'memory', target }))).toEqual(['업무 기억', '내 정보', 'other'])
  expect(learningTargetLabel({ subsystem: 'skills', target: 'memory' })).toBe('memory')
})
