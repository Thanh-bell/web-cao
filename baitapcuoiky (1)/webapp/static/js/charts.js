// webapp/static/js/charts.js

async function fetchTop10() {
  const res = await fetch('/api/top10');
  return res.json();
}

async function fetchRatings() {
  const res = await fetch('/api/rating_counts');
  return res.json();
}

async function draw() {
  const top10 = await fetchTop10();
  const titles = top10.map(x => x.title);
  const prices = top10.map(x => x.price);

  // ==== COLORS FOR BAR CHART ====
  const barColors = [
    '#4CAF50', '#2196F3', '#FFC107', '#E91E63', '#9C27B0',
    '#FF5722', '#3F51B5', '#00BCD4', '#8BC34A', '#795548'
  ];
// Đây chính là biểu đồ dạng thanh thẳng đứng để hiển thị giá 10 cuốn sách.//
  const ctx1 = document.getElementById('top10Chart').getContext('2d');
  new Chart(ctx1, {
    type: 'bar',
    data: {
      labels: titles,
      datasets: [{
        label: 'Price (£)',
        data: prices,
        backgroundColor: barColors,
        borderColor: '#222',
        borderWidth: 1
      }]
    },
    options: {
      responsive: true,
      plugins: {
        legend: { display: false }
      },
      scales: {
        x: {
          ticks: { autoSkip: true, maxTicksLimit: 10 }
        },
        y: {
          beginAtZero: true
        }
      }
    }
  });

  // ==== COLORS FOR PIE CHART ====
  const ratingData = await fetchRatings();
  const ratings = ratingData.map(x => x.rating);
  const counts = ratingData.map(x => x.count);

  const pieColors = [
    '#FF6384', '#36A2EB', '#FFCE56',
    '#66BB6A', '#9575CD'
  ];
// Đây là biểu đồ hình tròn, chia lát để hiển thị số lượng sách theo rating.//
  const ctx2 = document.getElementById('ratingChart').getContext('2d');
  new Chart(ctx2, {
    type: 'pie',
    data: {
      labels: ratings,
      datasets: [{
        label: 'Counts',
        data: counts,
        backgroundColor: pieColors
      }]
    },
    options: { responsive: true }
  });
}

window.onload = draw;
