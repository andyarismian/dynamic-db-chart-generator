<template>
  <div class="table-display card">
    <div class="card-header">
      <h5 class="mb-0">
        <i class="bi bi-table"></i>
        {{ tableData.title || 'Tabel Data' }}
      </h5>
    </div>
    <div class="card-body">
      <div class="table-responsive">
        <table class="table table-striped table-hover">
          <thead>
            <tr>
              <th v-for="(header, index) in tableData.headers" :key="index">
                {{ header }}
              </th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="(row, rowIndex) in paginatedRows" :key="rowIndex">
              <td v-for="(cell, cellIndex) in row" :key="cellIndex">
                {{ cell }}
              </td>
            </tr>
          </tbody>
        </table>
      </div>

      <!-- Pagination -->
      <nav v-if="totalPages > 1" aria-label="Table pagination">
        <ul class="pagination justify-content-center">
          <li class="page-item" :class="{ disabled: currentPage === 1 }">
            <a class="page-link" href="#" @click.prevent="changePage(currentPage - 1)">
              Previous
            </a>
          </li>
          <li 
            v-for="page in displayPages" 
            :key="page" 
            class="page-item" 
            :class="{ active: page === currentPage }"
          >
            <a class="page-link" href="#" @click.prevent="changePage(page)">
              {{ page }}
            </a>
          </li>
          <li class="page-item" :class="{ disabled: currentPage === totalPages }">
            <a class="page-link" href="#" @click.prevent="changePage(currentPage + 1)">
              Next
            </a>
          </li>
        </ul>
      </nav>

      <div class="text-center text-muted">
        Showing {{ startRow }} to {{ endRow }} of {{ tableData.rows.length }} entries
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

export default {
  name: 'TableDisplay',
  props: {
    tableData: {
      type: Object,
      required: true,
      validator: (value) => {
        return value.headers && Array.isArray(value.headers) && 
               value.rows && Array.isArray(value.rows)
      }
    },
    rowsPerPage: {
      type: Number,
      default: 50
    }
  },
  setup(props) {
    const currentPage = ref(1)

    const totalPages = computed(() => {
      return Math.ceil(props.tableData.rows.length / props.rowsPerPage)
    })

    const paginatedRows = computed(() => {
      const start = (currentPage.value - 1) * props.rowsPerPage
      const end = start + props.rowsPerPage
      return props.tableData.rows.slice(start, end)
    })

    const startRow = computed(() => {
      return (currentPage.value - 1) * props.rowsPerPage + 1
    })

    const endRow = computed(() => {
      const end = currentPage.value * props.rowsPerPage
      return end > props.tableData.rows.length ? props.tableData.rows.length : end
    })

    const displayPages = computed(() => {
      const pages = []
      const maxDisplay = 5
      let start = Math.max(1, currentPage.value - Math.floor(maxDisplay / 2))
      let end = Math.min(totalPages.value, start + maxDisplay - 1)

      if (end - start < maxDisplay - 1) {
        start = Math.max(1, end - maxDisplay + 1)
      }

      for (let i = start; i <= end; i++) {
        pages.push(i)
      }
      return pages
    })

    const changePage = (page) => {
      if (page >= 1 && page <= totalPages.value) {
        currentPage.value = page
      }
    }

    return {
      currentPage,
      totalPages,
      paginatedRows,
      startRow,
      endRow,
      displayPages,
      changePage
    }
  }
}
</script>

<style scoped>
.table-display {
  margin: 1rem 0;
}

.card-header {
  background-color: #f8f9fa;
}

.table-responsive {
  max-height: 500px;
  overflow-y: auto;
}

.table {
  margin-bottom: 0;
}

.pagination {
  margin-top: 1rem;
  margin-bottom: 0.5rem;
}
</style>
