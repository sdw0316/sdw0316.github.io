// Brunch post → writing/src/<number>.html
//
// Brunch blocks scripted fetches, so new posts are imported from the browser:
// 1. Open the post on brunch.co.kr (e.g. https://brunch.co.kr/@8a843566c9dd4d9/31).
// 2. Open DevTools (F12) → Console, paste this whole file, press Enter.
// 3. The converted source is copied to the clipboard. Save it as
//    writing/src/<number>.html, add the number to assets/data/writing-config.json,
//    and push. The daily job (or `python scripts/update_writing.py`) builds the page.
//
// It keeps paragraphs, blank lines, headings, both quote styles, the three
// divider styles, single images (with width and caption), image grids, bold,
// strikethrough, links and explicit text colors. Images stay on Brunch's CDN.
(() => {
  const doc = document;
  const esc = s => s.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;');
  const attr = s => esc(s).replace(/"/g, '&quot;');
  const img = u => u.replace(/^.*fname=/, '').replace(/^https?:\/\/t1\.kakaocdn\.net\/brunch\/service\/user\//, 'brunch:');
  function inline(node) {
    let out = '';
    for (const c of node.childNodes) {
      if (c.nodeType === 3) { out += esc(c.textContent.replace(/ /g, ' ')); continue; }
      if (c.nodeType !== 1) continue;
      const t = c.tagName, inner = inline(c);
      if (t === 'BR') out += '<br>';
      else if (t === 'B' || t === 'STRONG') out += inner.trim() ? '<b>' + inner + '</b>' : inner;
      else if (t === 'I' || t === 'EM') out += '<i>' + inner + '</i>';
      else if (t === 'U') out += '<u>' + inner + '</u>';
      else if (t === 'STRIKE' || t === 'S' || t === 'DEL') out += '<s>' + inner + '</s>';
      else if (t === 'A') out += '<a href="' + attr(c.getAttribute('href') || '') + '">' + inner + '</a>';
      else if (t === 'SPAN') {
        const m = (c.getAttribute('style') || '').match(/(?:^|;)\s*color:\s*(#[0-9a-fA-F]{3,6})/);
        out += m ? '<span style="color:' + m[1] + '">' + inner + '</span>' : inner;
      } else out += inner;
    }
    return out;
  }
  const clean = h => h.replace(/(<br>)+$/, '').replace(/\s+$/, '');
  const blocks = [];
  for (const item of doc.querySelectorAll('.wrap_body .wrap_item')) {
    const cl = item.classList, t = item.tagName;
    if (cl.contains('item_type_text')) {
      const body = clean(inline(item));
      const empty = !body.replace(/<br>|<\/?b>|\s/g, '');
      if (t === 'BLOCKQUOTE') {
        const kind = cl.contains('blockquote_type1') ? 'quote-center' : cl.contains('blockquote_type2') ? 'quote-line' : 'quote-box';
        blocks.push('<blockquote class="' + kind + '">' + body + '</blockquote>');
      } else if (t === 'H2' || t === 'H3' || t === 'H4') {
        blocks.push(empty ? '<p class="blank"></p>' : '<' + t.toLowerCase() + '>' + body.replace(/<\/?b>/g, '') + '</' + t.toLowerCase() + '>');
      } else {
        blocks.push(empty ? '<p class="blank"></p>' : '<p>' + body + '</p>');
      }
    } else if (cl.contains('item_type_hr')) {
      const kind = cl.contains('hr_type_3') ? 'logo' : cl.contains('hr_type_6') ? 'long' : 'short';
      blocks.push('<hr class="hr-' + kind + '">');
    } else if (cl.contains('item_type_img') || cl.contains('item_type_gridGallery')) {
      let data = {};
      try { data = JSON.parse(item.getAttribute('data-app') || '{}'); } catch (e) {}
      let imgs = (data.images || []).map(i => ({ url: i.url, w: +i.width || 0, h: +i.height || 0, ratio: i.widthRatio }));
      if (!imgs.length) imgs = [...item.querySelectorAll('img')].map(i => ({ url: i.getAttribute('src') || '', w: 0, h: 0 }));
      const caption = data.caption || (item.querySelector('.text_caption') || {}).textContent || '';
      const narrow = data.displayOption === 'InnerCenter' || cl.contains('img_align_center');
      const tag = i => '<img src="' + attr(img(i.url)) + '"' + (i.w && i.h ? ' width="' + i.w + '" height="' + i.h + '"' : '') + '>';
      let fig;
      if (imgs.length > 1) {
        fig = '<figure class="grid"><div class="grid-row">' + imgs.map(i => '<div style="flex-basis:' + (i.ratio || (100 / imgs.length) + '%') + '">' + tag(i) + '</div>').join('') + '</div>';
      } else {
        const i = imgs[0];
        fig = '<figure' + (narrow && i.w ? ' class="narrow" style="max-width:' + Math.min(i.w, 700) + 'px"' : '') + '>' + tag(i);
      }
      blocks.push(fig + (caption.trim() ? '<figcaption>' + esc(caption.trim()) + '</figcaption>' : '') + '</figure>');
    } else {
      blocks.push('<!-- unsupported: ' + [...cl].join(' ') + ' -->');
    }
  }
  const out = [];
  for (const b of blocks) { if (b === '<p class="blank"></p>' && !out.length) continue; out.push(b); }
  while (out[out.length - 1] === '<p class="blank"></p>') out.pop();
  const coverStyle = (doc.querySelector('.cover_image') && doc.querySelector('.cover_image').getAttribute('style')) || '';
  const cm = coverStyle.match(/fname=([^)"']+)/);
  const title = doc.querySelector('.cover_title').textContent.trim();
  const sub = ((doc.querySelector('.cover_sub_title') || {}).textContent || '').trim();
  const text = '<!--\ntitle: ' + title + '\nsubtitle: ' + sub + '\ncover: ' + (cm ? img(cm[1]) : '') + '\n-->\n' + out.join('\n') + '\n';
  const unsupported = (text.match(/unsupported/g) || []).length;
  (typeof copy === 'function' ? Promise.resolve(copy(text)) : navigator.clipboard.writeText(text))
    .then(() => console.log('Copied ' + text.length + ' characters' + (unsupported ? ' (' + unsupported + ' unsupported blocks, check them)' : '') + '. Save as writing/src/' + location.pathname.split('/').pop() + '.html'));
})();
