import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import SignalBoard from '../SignalBoard.vue'

describe('SignalBoard', () => {
  it('renders signal rows', () => {
    const wrapper = mount(SignalBoard, {
      props: {
        signals: [
          { instrument: '510300', horizon: 'medium', score: 72, label: 'bullish', confidence: 0.8 },
        ],
      },
    })

    expect(wrapper.findAll('tbody tr')).toHaveLength(1)
    expect(wrapper.text()).toContain('510300')
    expect(wrapper.text()).toContain('bullish')
  })

  it('renders empty state', () => {
    const wrapper = mount(SignalBoard, { props: { signals: [] } })

    expect(wrapper.text()).toContain('暂无信号')
  })

  it('renders error state', () => {
    const wrapper = mount(SignalBoard, { props: { signals: [], error: 'boom' } })

    expect(wrapper.text()).toContain('加载失败')
    expect(wrapper.text()).toContain('boom')
  })
})