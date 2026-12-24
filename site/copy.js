// A button to copy each question for the agent, and each script of "See the code"
for (const text of document.querySelectorAll('#ask-your-agent pre, .editor')) {
  const button = Object.assign(document.createElement('button'), {textContent: 'Copy', type: 'button', className: 'copy'})
  button.onclick = async () => {
    try { await navigator.clipboard.writeText(text.textContent); button.textContent = 'Copied' }
    catch { getSelection().selectAllChildren(text); button.textContent = document.execCommand('copy') ? 'Copied' : 'Selected: copy it' }  // without https
    setTimeout(() => button.textContent = 'Copy', 2000)
  }
  text.before(button)
}
