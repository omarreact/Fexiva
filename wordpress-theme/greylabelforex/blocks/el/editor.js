(function (wp) {
  var el = wp.element.createElement, RawHTML = wp.element.RawHTML;
  var be = wp.blockEditor, cm = wp.components;
  var useBlockProps = be.useBlockProps, InnerBlocks = be.InnerBlocks, RichText = be.RichText, InspectorControls = be.InspectorControls;
  var T = window.glTheme || { uri: '', home: '' };
  var MAP = { 'for': 'htmlFor', tabindex: 'tabIndex', maxlength: 'maxLength', autocomplete: 'autoComplete', novalidate: 'noValidate', srcset: 'srcSet', colspan: 'colSpan', rowspan: 'rowSpan', readonly: 'readOnly' };
  function fix(s) { return typeof s === 'string' ? s.split('@@THEME@@').join(T.uri).split('@@HOME@@/').join(T.home) : s; }
  function toProps(attrs, tag) {
    var o = {};
    Object.keys(attrs || {}).forEach(function (k) {
      if (k === 'style' || k === 'action' || k === 'method' || k === 'href' || /^on/i.test(k)) return;
      var v = attrs[k];
      if (v === '' && (k === 'required' || k === 'hidden' || k === 'novalidate' || k === 'readonly')) v = true;
      o[MAP[k] || k] = fix(v);
    });
    return o;
  }
  function Edit(props) {
    var a = props.attributes, set = props.setAttributes;
    var tag = a.tag || 'div', kind = a.kind || 'box', attrs = a.attrs || {};
    var edTag = (tag === 'form') ? 'div' : tag;
    var bp = useBlockProps(Object.assign({ className: a.cls || '' }, toProps(attrs, tag)));
    function setAttr(k, v) { var n = Object.assign({}, attrs); n[k] = v; set({ attrs: n }); }
    var fields = [el(cm.TextControl, { key: 'c', label: 'CSS classes', value: a.cls || '', onChange: function (v) { set({ cls: v }); } })];
    if (attrs.href !== undefined) fields.push(el(cm.TextControl, { key: 'h', label: 'Link (href)', value: attrs.href, onChange: function (v) { setAttr('href', v); } }));
    if (tag === 'img') {
      fields.push(el(cm.TextControl, { key: 's', label: 'Image URL', value: attrs.src || '', onChange: function (v) { setAttr('src', v); } }));
      fields.push(el(cm.TextControl, { key: 'al', label: 'Alt text', value: attrs.alt || '', onChange: function (v) { setAttr('alt', v); } }));
    }
    if (kind === 'raw') fields.push(el(cm.TextareaControl, { key: 'r', label: 'HTML', rows: 10, value: a.html || '', onChange: function (v) { set({ html: v }); } }));
    var inspector = el(InspectorControls, null, el(cm.PanelBody, { title: 'Element (' + tag + ')', initialOpen: true }, fields));
    var body;
    if (kind === 'box') body = el(edTag, bp, el(InnerBlocks, null));
    else if (kind === 'text') body = el(RichText, Object.assign({}, bp, { tagName: edTag, value: a.content || '', onChange: function (v) { set({ content: v }); }, placeholder: 'Text' }));
    else if (kind === 'void') body = (tag === 'img') ? el('img', bp) : el(tag, Object.assign({}, bp, { readOnly: true }));
    else body = el('div', Object.assign({}, bp, { style: { display: 'contents' } }), el(RawHTML, null, fix(a.html || '')));
    return el(wp.element.Fragment, null, inspector, body);
  }
  wp.blocks.registerBlockType('greylabel/el', {
    edit: Edit,
    save: function () { return el(InnerBlocks.Content, null); }
  });
})(window.wp);
