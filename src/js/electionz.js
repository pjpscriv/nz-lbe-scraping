// To be run on https://www.electionz.com/LGE2025_resource/results.html

(() => {
  const lists = document.querySelectorAll('.list-group')
  
  const local_els = lists[0]
  const regional_els = lists[1]
  
  const local_links    = Array.from(local_els.querySelectorAll('.list-group-item')).map(i => ({
    link: i.href,
    name: i.innerText
  }))
  const regional_links = Array.from(regional_els.querySelectorAll('.list-group-item')).map(i => ({
    link: i.href,
    name: i.innerText
  }))
  
  return {
    local_links,
    regional_links
  }
})()
