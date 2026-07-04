/**
 * 星澜图书智能管理系统 - 核心前端业务逻辑 (app.js)
 * 采用 Vue 3 + Chart.js，完美接入 Flask 后端 API，实现数据动态渲染和完整的业务闭环
 */

const { createApp, ref, computed, onMounted, nextTick } = Vue;

createApp({
    setup() {
        // UI 状态
        const currentTab = ref('dashboard');
        const isSidebarOpen = ref(false);
        const systemTime = ref('');
        const notifications = ref([
            { id: 1, type: 'success', message: '星澜图书馆管理系统启动成功，API 接口已连通。', time: '刚刚', read: false },
            { id: 2, type: 'info', message: '示例数据已自动载入，包含 18 本图书及 5 名读者。', time: '1分钟前', read: false }
        ]);

        // 数据状态
        const stats = ref({
            summary: {
                book_types_count: 0,
                total_stock: 0,
                total_available: 0,
                total_readers: 0,
                total_borrow_records: 0,
                active_borrow_records: 0
            },
            popular_books: [],
            active_readers: [],
            recent_activities: []
        });

        const books = ref([]);
        const readers = ref([]);
        const borrowRecords = ref([]);

        // 搜索与过滤状态
        const bookSearchQuery = ref('');
        const bookCategoryFilter = ref('');
        const bookStatusFilter = ref('');

        const readerSearchQuery = ref('');

        const borrowSearchQuery = ref('');
        const borrowStatusFilter = ref('');

        // 模态弹窗控制
        const modals = ref({
            book: false,
            reader: false,
            borrow: false,
            return: false
        });

        // 表单数据
        const bookForm = ref({
            title: '',
            author: '',
            isbn: '',
            category: '',
            publish_date: '',
            stock: 1,
            cover_url: '',
            description: ''
        });
        const editingBookId = ref(null);

        const readerForm = ref({
            name: '',
            phone: '',
            email: ''
        });
        const editingReaderId = ref(null);

        const borrowForm = ref({
            book_id: '',
            reader_id: '',
            borrow_date: new Date().toISOString().split('T')[0]
        });

        const selectedReturnRecordId = ref('');
        const selectedReturnRecord = ref(null);

        // Chart 实例引用
        let trendChartInstance = null;
        let pieChartInstance = null;

        // 计算属性：当前 Tab 标题
        const currentTabTitle = computed(() => {
            switch (currentTab.value) {
                case 'dashboard': return '数据仪表盘';
                case 'books': return '图书资源管理';
                case 'readers': return '读者档案管理';
                case 'borrowings': return '借阅业务管理';
                default: return '星澜图书管理系统';
            }
        });

        // 计算属性：未读通知数
        const unreadNotificationsCount = computed(() => {
            return notifications.value.filter(n => !n.read).length;
        });

        // 计算属性：可借出的图书列表 (库存 > 0)
        const availableBooksForBorrow = computed(() => {
            return books.value.filter(b => b.available > 0);
        });

        // 计算属性：未归还的借阅记录
        const activeBorrowRecords = computed(() => {
            return borrowRecords.value.filter(r => r.status === 'borrowed');
        });

        // 计算属性：归还记录详情的应还日期和是否逾期
        const expectedReturnDate = computed(() => {
            if (!selectedReturnRecord.value) return '-';
            // 默认借阅期限 30 天
            const borrowDate = new Date(selectedReturnRecord.value.borrow_date);
            borrowDate.setDate(borrowDate.getDate() + 30);
            return borrowDate.toISOString().split('T')[0];
        });

        const isOverdue = computed(() => {
            if (!selectedReturnRecord.value) return false;
            const dueDate = new Date(expectedReturnDate.value);
            const today = new Date();
            return today > dueDate;
        });

        // ==================== 搜索过滤逻辑 ====================
        const filteredBooks = computed(() => {
            return books.value.filter(book => {
                const query = bookSearchQuery.value.toLowerCase().trim();
                const matchQuery = !query || 
                    book.title.toLowerCase().includes(query) || 
                    book.author.toLowerCase().includes(query) || 
                    book.isbn.toLowerCase().includes(query);
                
                const matchCategory = !bookCategoryFilter.value || book.category === bookCategoryFilter.value;
                
                let matchStatus = true;
                if (bookStatusFilter.value === 'available') {
                    matchStatus = book.available > 0;
                } else if (bookStatusFilter.value === 'borrowed') {
                    matchStatus = book.available === 0;
                }

                return matchQuery && matchCategory && matchStatus;
            });
        });

        const filteredReaders = computed(() => {
            return readers.value.filter(reader => {
                const query = readerSearchQuery.value.toLowerCase().trim();
                return !query || 
                    reader.name.toLowerCase().includes(query) || 
                    reader.phone.toLowerCase().includes(query) || 
                    (reader.email && reader.email.toLowerCase().includes(query));
            });
        });

        const filteredBorrows = computed(() => {
            return borrowRecords.value.filter(rec => {
                const query = borrowSearchQuery.value.toLowerCase().trim();
                const matchQuery = !query || 
                    rec.book_title.toLowerCase().includes(query) || 
                    rec.reader_name.toLowerCase().includes(query) || 
                    rec.reader_phone.toLowerCase().includes(query);

                const matchStatus = !borrowStatusFilter.value || rec.status === borrowStatusFilter.value;

                return matchQuery && matchStatus;
            });
        });

        // ==================== 数据获取 API 连通 ====================
        const fetchStats = async () => {
            try {
                const res = await fetch('/api/dashboard/stats');
                const result = await res.json();
                if (result.success) {
                    stats.value = result.data;
                }
            } catch (err) {
                console.error('获取统计数据失败:', err);
            }
        };

        const fetchBooks = async () => {
            try {
                const res = await fetch('/api/books');
                const result = await res.json();
                if (result.success) {
                    books.value = result.data;
                }
            } catch (err) {
                console.error('获取图书列表失败:', err);
            }
        };

        const fetchReaders = async () => {
            try {
                const res = await fetch('/api/readers');
                const result = await res.json();
                if (result.success) {
                    readers.value = result.data;
                }
            } catch (err) {
                console.error('获取读者列表失败:', err);
            }
        };

        const fetchBorrows = async () => {
            try {
                const res = await fetch('/api/borrows');
                const result = await res.json();
                if (result.success) {
                    borrowRecords.value = result.data;
                }
            } catch (err) {
                console.error('获取借阅记录失败:', err);
            }
        };

        const refreshAll = async () => {
            await Promise.all([fetchStats(), fetchBooks(), fetchReaders(), fetchBorrows()]);
            nextTick(() => {
                updateCharts();
            });
        };

        // ==================== 模态窗开关与重置 ====================
        const openBookModal = (book = null) => {
            if (book) {
                editingBookId.value = book.id;
                bookForm.value = {
                    title: book.title,
                    author: book.author,
                    isbn: book.isbn,
                    category: book.category || '',
                    publish_date: book.publish_date || '',
                    stock: book.stock,
                    cover_url: book.cover_url || '',
                    description: book.description || ''
                };
            } else {
                editingBookId.value = null;
                bookForm.value = {
                    title: '',
                    author: '',
                    isbn: '',
                    category: '',
                    publish_date: '',
                    stock: 1,
                    cover_url: '',
                    description: ''
                };
            }
            modals.value.book = true;
        };

        const openReaderModal = (reader = null) => {
            if (reader) {
                editingReaderId.value = reader.id;
                readerForm.value = {
                    name: reader.name,
                    phone: reader.phone,
                    email: reader.email || ''
                };
            } else {
                editingReaderId.value = null;
                readerForm.value = {
                    name: '',
                    phone: '',
                    email: ''
                };
            }
            modals.value.reader = true;
        };

        const openBorrowModal = () => {
            borrowForm.value = {
                book_id: '',
                reader_id: '',
                borrow_date: new Date().toISOString().split('T')[0]
            };
            modals.value.borrow = true;
        };

        const openReturnModal = (record = null) => {
            selectedReturnRecordId.value = record ? record.id : '';
            selectedReturnRecord.value = record;
            modals.value.return = true;
        };

        const closeModal = (type) => {
            modals.value[type] = false;
            if (type === 'book') editingBookId.value = null;
            if (type === 'reader') editingReaderId.value = null;
            if (type === 'return') {
                selectedReturnRecordId.value = '';
                selectedReturnRecord.value = null;
            }
        };

        // ==================== 业务提交逻辑 (API 调用) ====================
        const submitBook = async () => {
            const url = editingBookId.value ? `/api/books/${editingBookId.value}` : '/api/books';
            const method = editingBookId.value ? 'PUT' : 'POST';
            try {
                const res = await fetch(url, {
                    method: method,
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(bookForm.value)
                });
                const result = await res.json();
                if (result.success) {
                    showToast(editingBookId.value ? '图书更新成功！' : '图书添加成功！', 'success');
                    closeModal('book');
                    refreshAll();
                } else {
                    showToast(result.message || '操作失败', 'error');
                }
            } catch (err) {
                showToast('API 请求发生错误', 'error');
            }
        };

        const deleteBook = async (id) => {
            if (!confirm('确定要删除这本图书吗？该操作不可逆，且会连带删除借阅记录。')) return;
            try {
                const res = await fetch(`/api/books/${id}`, { method: 'DELETE' });
                const result = await res.json();
                if (result.success) {
                    showToast('图书已删除！', 'success');
                    refreshAll();
                } else {
                    showToast(result.message || '删除失败', 'error');
                }
            } catch (err) {
                showToast('API 请求发生错误', 'error');
            }
        };

        const submitReader = async () => {
            const url = editingReaderId.value ? `/api/readers/${editingReaderId.value}` : '/api/readers';
            const method = editingReaderId.value ? 'PUT' : 'POST';
            try {
                const res = await fetch(url, {
                    method: method,
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(readerForm.value)
                });
                const result = await res.json();
                if (result.success) {
                    showToast(editingReaderId.value ? '读者档案更新成功！' : '读者建立成功！', 'success');
                    closeModal('reader');
                    refreshAll();
                } else {
                    showToast(result.message || '操作失败', 'error');
                }
            } catch (err) {
                showToast('API 请求发生错误', 'error');
            }
        };

        const deleteReader = async (id) => {
            if (!confirm('确定要注销此读者吗？该操作将删除该读者的所有信息。')) return;
            try {
                const res = await fetch(`/api/readers/${id}`, { method: 'DELETE' });
                const result = await res.json();
                if (result.success) {
                    showToast('读者已成功注销。', 'success');
                    refreshAll();
                } else {
                    showToast(result.message || '注销失败', 'error');
                }
            } catch (err) {
                showToast('API 请求发生错误', 'error');
            }
        };

        const submitBorrow = async () => {
            try {
                const res = await fetch('/api/borrows', {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify(borrowForm.value)
                });
                const result = await res.json();
                if (result.success) {
                    showToast('借书登记成功！', 'success');
                    closeModal('borrow');
                    
                    // 动态插入通知
                    const book = books.value.find(b => b.id == borrowForm.value.book_id);
                    const reader = readers.value.find(r => r.id == borrowForm.value.reader_id);
                    notifications.value.unshift({
                        id: Date.now(),
                        type: 'info',
                        message: `读者 ${reader?.name || '未知'} 成功借出《${book?.title || '图书'}》一册。`,
                        time: '刚刚',
                        read: false
                    });
                    
                    refreshAll();
                } else {
                    showToast(result.message || '借出失败', 'error');
                }
            } catch (err) {
                showToast('API 请求发生错误', 'error');
            }
        };

        const submitReturn = async () => {
            try {
                const res = await fetch(`/api/borrows/${selectedReturnRecordId.value}/return`, {
                    method: 'POST',
                    headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ return_date: new Date().toISOString().split('T')[0] })
                });
                const result = await res.json();
                if (result.success) {
                    showToast('归还办理成功，库存已更新！', 'success');
                    
                    // 动态插入通知
                    if (selectedReturnRecord.value) {
                        notifications.value.unshift({
                            id: Date.now(),
                            type: 'success',
                            message: `图书《${selectedReturnRecord.value.book_title}》已顺利归还至馆藏。`,
                            time: '刚刚',
                            read: false
                        });
                    }
                    
                    closeModal('return');
                    refreshAll();
                } else {
                    showToast(result.message || '还书失败', 'error');
                }
            } catch (err) {
                showToast('API 请求发生错误', 'error');
            }
        };

        const updateReturnInfo = () => {
            if (selectedReturnRecordId.value) {
                const rec = activeBorrowRecords.value.find(r => r.id == selectedReturnRecordId.value);
                selectedReturnRecord.value = rec || null;
            } else {
                selectedReturnRecord.value = null;
            }
        };

        // ==================== 图表可视化绘制 (Chart.js) ====================
        const updateCharts = () => {
            // 1. 最近借阅走势线图
            const trendCtx = document.getElementById('trendChart');
            if (trendCtx) {
                // 计算最近 7 天的借阅量走势
                const labels = [];
                const data = [];
                for (let i = 6; i >= 0; i--) {
                    const d = new Date();
                    d.setDate(d.getDate() - i);
                    const dateStr = d.toISOString().split('T')[0];
                    labels.push(dateStr.slice(5)); // 显示 MM-DD

                    const count = borrowRecords.value.filter(r => r.borrow_date === dateStr).length;
                    data.push(count);
                }

                if (trendChartInstance) trendChartInstance.destroy();
                trendChartInstance = new Chart(trendCtx, {
                    type: 'line',
                    data: {
                        labels: labels,
                        datasets: [{
                            label: '借书数量',
                            data: data,
                            borderColor: '#00f2fe',
                            backgroundColor: 'rgba(0, 242, 254, 0.08)',
                            borderWidth: 2,
                            pointBackgroundColor: '#00f2fe',
                            pointHoverBackgroundColor: '#fff',
                            fill: true,
                            tension: 0.4
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: { display: false }
                        },
                        scales: {
                            y: {
                                grid: { color: 'rgba(255, 255, 255, 0.05)' },
                                ticks: { color: '#94a3b8', font: { size: 10 }, stepSize: 1 }
                            },
                            x: {
                                grid: { display: false },
                                ticks: { color: '#94a3b8', font: { size: 10 } }
                            }
                        }
                    }
                });
            }

            // 2. 分类占比饼图
            const pieCtx = document.getElementById('pieChart');
            if (pieCtx) {
                const categoryCounts = {
                    '文学': 0, '科技': 0, '历史': 0, '艺术': 0, '哲学': 0, '经管': 0, '其它': 0
                };
                books.value.forEach(book => {
                    const cat = book.category || '其它';
                    if (categoryCounts.hasOwnProperty(cat)) {
                        categoryCounts[cat] += book.stock;
                    } else {
                        categoryCounts['其它'] += book.stock;
                    }
                });

                const labels = Object.keys(categoryCounts).filter(k => categoryCounts[k] > 0);
                const data = labels.map(k => categoryCounts[k]);

                if (pieChartInstance) pieChartInstance.destroy();
                
                if (labels.length === 0) {
                    labels.push('暂无图书');
                    data.push(1);
                }

                pieChartInstance = new Chart(pieCtx, {
                    type: 'doughnut',
                    data: {
                        labels: labels,
                        datasets: [{
                            data: data,
                            backgroundColor: [
                                '#00f2fe', '#8b5cf6', '#ff9966', '#ff5e62', '#38ef7d', '#4facfe', '#64748b'
                            ],
                            borderWidth: 0
                        }]
                    },
                    options: {
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: {
                            legend: {
                                position: 'bottom',
                                labels: { color: '#94a3b8', font: { size: 10 }, boxWidth: 10 }
                            }
                        },
                        cutout: '70%'
                    }
                });
            }
        };

        // ==================== 工具辅助方法 ====================
        const switchTab = (tab) => {
            currentTab.value = tab;
            isSidebarOpen.value = false;
        };

        const showToast = (message, type = 'success') => {
            const container = document.getElementById('toastContainer');
            if (!container) return;
            
            const toast = document.createElement('div');
            toast.className = `toast toast-${type}`;
            
            const icon = document.createElement('i');
            icon.className = `toast-icon fa-solid ${
                type === 'success' ? 'fa-circle-check' : 
                type === 'error' ? 'fa-circle-xmark' : 'fa-circle-exclamation'
            }`;
            
            const text = document.createElement('span');
            text.innerText = message;
            
            toast.appendChild(icon);
            toast.appendChild(text);
            container.appendChild(toast);
            
            setTimeout(() => {
                toast.classList.add('removing');
                toast.addEventListener('animationend', () => {
                    toast.remove();
                });
            }, 3000);
        };

        const markAllNotificationsAsRead = () => {
            notifications.value.forEach(n => n.read = true);
            showToast('已将所有通知设为已读', 'success');
        };

        const markNotiRead = (noti) => {
            noti.read = true;
        };

        const notiIconClass = (type) => {
            switch (type) {
                case 'success': return 'fa-solid fa-circle-check';
                case 'warning': return 'fa-solid fa-triangle-exclamation';
                default: return 'fa-solid fa-circle-info';
            }
        };

        const handleLogout = () => {
            if (confirm('确认注销并退出星澜图书系统？')) {
                showToast('系统安全退出成功。', 'info');
            }
        };

        const initClock = () => {
            const updateClock = () => {
                const now = new Date();
                const year = now.getFullYear();
                const month = String(now.getMonth() + 1).padStart(2, '0');
                const date = String(now.getDate()).padStart(2, '0');
                const hours = String(now.getHours()).padStart(2, '0');
                const minutes = String(now.getMinutes()).padStart(2, '0');
                const seconds = String(now.getSeconds()).padStart(2, '0');
                systemTime.value = `${year}年${month}月${date}日 ${hours}:${minutes}:${seconds}`;
            };
            updateClock();
            setInterval(updateClock, 1000);
        };

        onMounted(() => {
            initClock();
            refreshAll();
        });

        return {
            currentTab,
            isSidebarOpen,
            systemTime,
            notifications,
            stats,
            books,
            readers,
            borrowRecords,
            bookSearchQuery,
            bookCategoryFilter,
            bookStatusFilter,
            readerSearchQuery,
            borrowSearchQuery,
            borrowStatusFilter,
            modals,
            bookForm,
            editingBookId,
            readerForm,
            editingReaderId,
            borrowForm,
            selectedReturnRecordId,
            selectedReturnRecord,
            currentTabTitle,
            unreadNotificationsCount,
            availableBooksForBorrow,
            activeBorrowRecords,
            expectedReturnDate,
            isOverdue,
            filteredBooks,
            filteredReaders,
            filteredBorrows,
            switchTab,
            openBookModal,
            openReaderModal,
            openBorrowModal,
            openReturnModal,
            closeModal,
            submitBook,
            deleteBook,
            submitReader,
            deleteReader,
            submitBorrow,
            submitReturn,
            updateReturnInfo,
            markAllNotificationsAsRead,
            markNotiRead,
            notiIconClass,
            handleLogout,
            refreshAll
        };
    }
}).mount('#app');
