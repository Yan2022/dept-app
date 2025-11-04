(async function () {
  const period = window.__REPORT_PERIOD__;
  if (!period) return;

  const urlAvg = new URL(window.__URL_AVG__, window.location.origin);
  urlAvg.searchParams.set('period', period);

  const urlSat = new URL(window.__URL_SAT__, window.location.origin);
  urlSat.searchParams.set('period', period);

  // Загружаем обе выборки параллельно
  const [avgResp, satResp] = await Promise.all([fetch(urlAvg), fetch(urlSat)]);
  if (!avgResp.ok || !satResp.ok) return;

  const avgData = await avgResp.json(); // ожидаем [{discipline, avg_grade, n}, ...]
  const satData = await satResp.json(); // ожидаем [{discipline, index_value}, ...]

  // Приведём к единым массивам с общей осью discipline
  const labels = avgData.map(x => x.discipline);
  const avgValues = avgData.map(x => Number(x.avg_grade));
  // находим sat в порядке дисциплин avg
  const satMap = Object.fromEntries(satData.map(x => [x.discipline, Number(x.index_value)]));
  const satValues = labels.map(name => satMap[name] ?? null);

  // График средних оценок
  const ctxAvg = document.getElementById('chartAvg');
  if (ctxAvg) {
    new Chart(ctxAvg, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Средний балл',
          data: avgValues
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: true },
          tooltip: { enabled: true },
          title: { display: false }
        },
        scales: {
          y: { beginAtZero: true, suggestedMax: 5 }
        }
      }
    });
  }

  // График удовлетворенности
  const ctxSat = document.getElementById('chartSat');
  if (ctxSat) {
    new Chart(ctxSat, {
      type: 'bar',
      data: {
        labels,
        datasets: [{
          label: 'Индекс удовлетворённости',
          data: satValues
        }]
      },
      options: {
        responsive: true,
        plugins: {
          legend: { display: true },
          tooltip: { enabled: true },
          title: { display: false }
        },
        scales: {
          y: { beginAtZero: true, suggestedMax: 100 }
        }
      }
    });
  }
})();
