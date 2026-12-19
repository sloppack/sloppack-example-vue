document.querySelector('#save').onclick = () => {
  const art = document.querySelector('svg').cloneNode(true)
  const background = document.createElementNS('http://www.w3.org/2000/svg', 'rect')
  background.setAttribute('width', '640')
  background.setAttribute('height', '420')
  background.setAttribute('fill', '#121324')
  art.prepend(background)
  const blob = new Blob([new XMLSerializer().serializeToString(art)], {type: 'image/svg+xml'})
  const link = document.createElement('a')
  link.href = URL.createObjectURL(blob)
  link.download = 'vue-print.svg'
  link.click()
  setTimeout(() => URL.revokeObjectURL(link.href), 1000)
}
