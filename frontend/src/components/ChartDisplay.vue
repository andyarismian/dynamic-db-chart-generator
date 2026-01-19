<template>
  <div class="chart-display card">
    <div class="card-header">
      <h5 class="mb-0">
        <i class="bi bi-bar-chart-fill"></i>
        {{ chartData.title || 'Grafik' }}
      </h5>
    </div>
    <div class="card-body">
      <canvas ref="chartCanvas"></canvas>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, watch } from 'vue'
import { Chart, registerables } from 'chart.js'

// Register Chart.js components
Chart.register(...registerables)

export default {
  name: 'ChartDisplay',
  props: {
    chartData: {
      type: Object,
      required: true,
      validator: (value) => {
        return value.labels && value.datasets && value.type
      }
    }
  },
  setup(props) {
    const chartCanvas = ref(null)
    let chartInstance = null

    const createChart = () => {
      if (chartInstance) {
        chartInstance.destroy()
      }

      const ctx = chartCanvas.value.getContext('2d')
      
      chartInstance = new Chart(ctx, {
        type: props.chartData.type || 'bar',
        data: {
          labels: props.chartData.labels,
          datasets: props.chartData.datasets.map(dataset => ({
            label: dataset.label || 'Data',
            data: dataset.data,
            backgroundColor: dataset.backgroundColor || [
              'rgba(255, 99, 132, 0.6)',
              'rgba(54, 162, 235, 0.6)',
              'rgba(255, 206, 86, 0.6)',
              'rgba(75, 192, 192, 0.6)',
              'rgba(153, 102, 255, 0.6)',
              'rgba(255, 159, 64, 0.6)'
            ],
            borderColor: dataset.borderColor || [
              'rgba(255, 99, 132, 1)',
              'rgba(54, 162, 235, 1)',
              'rgba(255, 206, 86, 1)',
              'rgba(75, 192, 192, 1)',
              'rgba(153, 102, 255, 1)',
              'rgba(255, 159, 64, 1)'
            ],
            borderWidth: 1
          }))
        },
        options: {
          responsive: true,
          maintainAspectRatio: true,
          plugins: {
            legend: {
              display: true,
              position: 'top'
            },
            tooltip: {
              enabled: true
            }
          },
          scales: props.chartData.type !== 'pie' && props.chartData.type !== 'doughnut' ? {
            y: {
              beginAtZero: true
            }
          } : {}
        }
      })
    }

    onMounted(() => {
      createChart()
    })

    watch(() => props.chartData, () => {
      createChart()
    }, { deep: true })

    return {
      chartCanvas
    }
  }
}
</script>

<style scoped>
.chart-display {
  margin: 1rem 0;
}

.card-header {
  background-color: #f8f9fa;
}

canvas {
  max-height: 400px;
}
</style>
