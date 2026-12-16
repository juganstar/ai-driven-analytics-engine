// Only switch between precomputed populations. Never aggregate on the client.
const controls = document.querySelectorAll('[data-select]');
function draw() {
  document.querySelectorAll('[data-series]').forEach(node => {
    if (!node.offsetWidth) return;
    const series = JSON.parse(node.dataset.series);
    const labels = series.map(s => s.label);
    const values = series.map(s => s.value);
    const text = series.map(s => s.text);
    node.setAttribute('aria-label', series.map(s => s.label + ' ' + s.text).join(', '));
    Plotly.react(node, [{
      type: 'bar', x: labels, y: values, text, textposition: 'outside',
      textfont: {size: node.offsetWidth < 390 ? 11 : 14, color: '#143348', weight: 650},
      cliponaxis: false, hovertemplate: '%{x}<br>%{text}<extra></extra>',
      marker: {color: '#138379', cornerradius: 5}
    }], {
      margin: {l: 6, r: 6, b: 32, t: 30}, bargap: 0.39,
      font: {family: 'Segoe UI, Arial, sans-serif', size: 13, color: '#43586a'},
      xaxis: {fixedrange: true, type: 'category'},
      yaxis: {fixedrange: true, rangemode: 'tozero', showticklabels: false,
              gridcolor: '#e7eef1', zerolinecolor: '#aac0c6'},
      paper_bgcolor: 'transparent', plot_bgcolor: 'transparent'
    }, {displayModeBar: false, responsive: true, showTips: false});
  });
}
function display(control, value) {
  control.querySelectorAll('button').forEach(button =>
    button.setAttribute('aria-pressed', String(button.dataset.value === value)));
  document.querySelectorAll('[data-group="' + control.dataset.select + '"]').forEach(view =>
    view.hidden = view.dataset.key !== value);
}
controls.forEach(control => {
  if (control.matches('select')) {
    display(control, control.value);
    control.onchange = () => { display(control, control.value); draw(); };
  } else {
    control.onclick = e => {
      if (!e.target.dataset.value) return;
      display(control, e.target.dataset.value);
      draw();
    };
  }
});
draw();
