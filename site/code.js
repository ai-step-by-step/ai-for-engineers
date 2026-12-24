// The tabs of "See the code". Without this file, the versions are one after the other
for (const list of document.querySelectorAll('.code [role=tablist]')) {
  const tabs = [...list.children]
  const show = (chosen) => {
    for (const tab of tabs) {
      tab.setAttribute('aria-selected', tab === chosen)
      tab.tabIndex = tab === chosen ? 0 : -1
      document.getElementById(tab.getAttribute('aria-controls')).hidden = tab !== chosen
    }
  }
  tabs.forEach((tab, i) => {
    tab.onclick = () => show(tab)
    tab.onkeydown = (event) => {
      const next = {ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: -1}[event.key]
      if (next === undefined) return
      event.preventDefault()
      const other = tabs.at(next % tabs.length)
      show(other)
      other.focus()
    }
  })
  show(tabs[0])
}
