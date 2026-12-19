import { mount } from '@vue/test-utils'
import { describe, expect, it } from 'vitest'
import ReportDetail from '../ReportDetail.vue'

describe('ReportDetail', () => {
  it('renders report content', () => {
    const wrapper = mount(ReportDetail, {
      props: { report: { instrument: '510300', contentMd: '# 研报正文' } },
    })

    expect(wrapper.text()).toContain('510300')
    expect(wrapper.text()).toContain('研报正文')
  })

  it('renders empty state', () => {
    const wrapper = mount(ReportDetail, { props: { report: null } })

    expect(wrapper.text()).toContain('暂无研报')
  })

  it('renders error state', () => {
    const wrapper = mount(ReportDetail, { props: { report: null, error: 'timeout' } })

    expect(wrapper.text()).toContain('加载失败')
  })
})