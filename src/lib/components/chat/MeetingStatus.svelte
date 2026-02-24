<script>
	import { onMount } from 'svelte';

	export let booking = null;
	export let workflow = null;
	export let onApprove = null;
	export let onReject = null;

	const STATUS_CONFIG = {
		pending: {
			icon: '⏳',
			label: 'Chờ duyệt',
			color: 'bg-yellow-100 text-yellow-800 border-yellow-300',
			badge: 'bg-yellow-500'
		},
		approved: {
			icon: '✅',
			label: 'Đã duyệt',
			color: 'bg-green-100 text-green-800 border-green-300',
			badge: 'bg-green-500'
		},
		rejected: {
			icon: '❌',
			label: 'Từ chối',
			color: 'bg-red-100 text-red-800 border-red-300',
			badge: 'bg-red-500'
		},
		completed: {
			icon: '🏁',
			label: 'Hoàn thành',
			color: 'bg-blue-100 text-blue-800 border-blue-300',
			badge: 'bg-blue-500'
		},
		cancelled: {
			icon: '🚫',
			label: 'Đã hủy',
			color: 'bg-gray-100 text-gray-800 border-gray-300',
			badge: 'bg-gray-500'
		}
	};

	const EQUIPMENT_ICONS = {
		projector: '📽️',
		whiteboard: '📝',
		video_conf: '📹',
		tv: '📺',
		phone: '📞',
		ac: '❄️'
	};

	const CATERING_OPTIONS = [
		{ id: 'tea', name: 'Trà/Cà phê', price: 15000, icon: '☕' },
		{ id: 'buffet', name: 'Buffet', price: 120000, icon: '🍽️' },
		{ id: 'lunch', name: 'Lunch box', price: 80000, icon: '🥡' },
		{ id: 'fruit', name: 'Hoa quả', price: 50000, icon: '🍎' },
		{ id: 'water', name: 'Nước', price: 10000, icon: '💧' }
	];

	$: statusConfig = booking
		? STATUS_CONFIG[booking.status] || STATUS_CONFIG.pending
		: STATUS_CONFIG.pending;

	function formatDate(dateStr) {
		if (!dateStr) return '';
		const [year, month, day] = dateStr.split('-');
		return `${day}/${month}/${year}`;
	}

	function getInchargeAvatar(name) {
		if (!name) return 'https://ui-avatars.com/api/?name=Admin&background=0078D4&color=fff&size=128';
		return `https://ui-avatars.com/api/?name=${encodeURIComponent(name)}&background=0078D4&color=fff&size=128&bold=true`;
	}

	async function handleApprove() {
		if (onApprove) await onApprove(booking.id);
	}

	async function handleReject() {
		if (onReject) await onReject(booking.id);
	}
</script>

{#if booking}
	<div
		class="meeting-card bg-white dark:bg-gray-800 rounded-xl shadow-lg border border-gray-200 dark:border-gray-700 overflow-hidden"
	>
		<!-- Header -->
		<div class="bg-gradient-to-r from-blue-600 to-blue-700 px-5 py-4">
			<div class="flex items-center justify-between">
				<div class="flex items-center gap-3">
					<div class="w-10 h-10 rounded-lg bg-white/20 flex items-center justify-center">
						<span class="text-white text-lg">📅</span>
					</div>
					<div>
						<h3 class="text-white font-semibold text-lg">{booking.title || 'Cuộc họp'}</h3>
						<p class="text-blue-100 text-sm">Mã: {booking.id}</p>
					</div>
				</div>
				<div
					class="px-3 py-1.5 rounded-full bg-white/20 text-white text-sm font-medium flex items-center gap-1.5"
				>
					<span>{statusConfig.icon}</span>
					<span>{statusConfig.label}</span>
				</div>
			</div>
		</div>

		<!-- Main Content -->
		<div class="p-5 space-y-5">
			<!-- Date & Time & Room -->
			<div class="grid grid-cols-3 gap-4">
				<div class="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-3 text-center">
					<div class="text-gray-400 text-xs uppercase tracking-wide mb-1">Ngày</div>
					<div class="text-gray-900 dark:text-white font-semibold">{formatDate(booking.date)}</div>
				</div>
				<div class="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-3 text-center">
					<div class="text-gray-400 text-xs uppercase tracking-wide mb-1">Giờ</div>
					<div class="text-gray-900 dark:text-white font-semibold">
						{booking.start_time} - {booking.end_time}
					</div>
				</div>
				<div class="bg-gray-50 dark:bg-gray-700/50 rounded-lg p-3 text-center">
					<div class="text-gray-400 text-xs uppercase tracking-wide mb-1">Số người</div>
					<div class="text-gray-900 dark:text-white font-semibold">
						{booking.capacity || booking.room_capacity || 5} người
					</div>
				</div>
			</div>

			<!-- Room Info -->
			<div
				class="bg-blue-50 dark:bg-blue-900/20 rounded-lg p-4 border border-blue-100 dark:border-blue-800"
			>
				<div class="flex items-center gap-3">
					<div
						class="w-12 h-12 rounded-lg bg-blue-100 dark:bg-blue-800 flex items-center justify-center"
					>
						<span class="text-2xl">🏢</span>
					</div>
					<div class="flex-1">
						<div class="font-semibold text-gray-900 dark:text-white">
							{booking.room_name || 'Phòng họp'}
						</div>
						<div class="text-sm text-gray-500 dark:text-gray-400">
							{booking.room_code || 'HNO'} • Tầng {booking.room_floor || booking.floor || 1} • {booking.room_capacity ||
								booking.capacity ||
								10} chỗ
						</div>
					</div>
				</div>
			</div>

			<!-- Equipment -->
			{#if booking.room_equipment && booking.room_equipment.length > 0}
				<div>
					<div
						class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-2 flex items-center gap-2"
					>
						<span>🖥️</span>
						<span>Thiết bị phòng họp</span>
					</div>
					<div class="flex flex-wrap gap-2">
						{#each booking.room_equipment as eq}
							<span
								class="px-3 py-1.5 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded-lg text-sm flex items-center gap-1.5"
							>
								<span>{EQUIPMENT_ICONS[eq] || '•'}</span>
								<span class="capitalize">{eq.replace('_', ' ')}</span>
							</span>
						{/each}
					</div>
				</div>
			{/if}

			<!-- Catering Section -->
			<div class="border-t border-gray-200 dark:border-gray-700 pt-4">
				<div
					class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2"
				>
					<span>🍱</span>
					<span>Đề xuất catering</span>
					<span class="text-xs text-gray-400 font-normal">(Tùy chọn)</span>
				</div>
				<div class="grid grid-cols-2 gap-2">
					{#each CATERING_OPTIONS as item}
						<button
							class="p-3 rounded-lg border border-gray-200 dark:border-gray-600 hover:border-blue-400 hover:bg-blue-50 dark:hover:bg-blue-900/20 transition text-left"
						>
							<div class="flex items-center gap-2">
								<span class="text-lg">{item.icon}</span>
								<div class="flex-1">
									<div class="text-sm font-medium text-gray-700 dark:text-gray-300">
										{item.name}
									</div>
									<div class="text-xs text-gray-500">{item.price.toLocaleString()} VNĐ/người</div>
								</div>
							</div>
						</button>
					{/each}
				</div>
			</div>

			<!-- Approval Workflow -->
			<div class="border-t border-gray-200 dark:border-gray-700 pt-4">
				<div
					class="text-sm font-medium text-gray-700 dark:text-gray-300 mb-3 flex items-center gap-2"
				>
					<span>📊</span>
					<span>Approval Flow</span>
				</div>

				<!-- Workflow Steps -->
				<div class="space-y-3">
					<!-- Step 1-2: Completed -->
					<div class="flex items-center gap-3">
						<div
							class="w-8 h-8 rounded-full bg-green-100 dark:bg-green-900/30 flex items-center justify-center"
						>
							<svg
								class="w-4 h-4 text-green-600 dark:text-green-400"
								fill="none"
								stroke="currentColor"
								viewBox="0 0 24 24"
							>
								<path
									stroke-linecap="round"
									stroke-linejoin="round"
									stroke-width="2"
									d="M5 13l4 4L19 7"
								/>
							</svg>
						</div>
						<div class="flex-1">
							<div class="text-sm font-medium text-gray-600 dark:text-gray-400">
								Tìm & Đặt phòng
							</div>
							<div class="text-xs text-green-600 dark:text-green-400">Hoàn thành</div>
						</div>
					</div>

					<!-- Step 3: In Progress with Avatar -->
					<div class="flex items-center gap-3 pl-1">
						<div class="relative">
							<div
								class="w-10 h-10 rounded-full bg-yellow-100 dark:bg-yellow-900/30 flex items-center justify-center ring-2 ring-yellow-400 ring-offset-2"
							>
								{#if workflow?.incharge_avatar || booking.approver?.name}
									<img
										src={workflow?.incharge_avatar ||
											getInchargeAvatar(workflow?.incharge || booking.approver?.name)}
										alt="Avatar"
										class="w-full h-full rounded-full object-cover"
									/>
								{:else}
									<span class="text-lg">👤</span>
								{/if}
							</div>
							<div
								class="absolute -bottom-1 -right-1 w-5 h-5 bg-yellow-500 rounded-full flex items-center justify-center border-2 border-white dark:border-gray-800"
							>
								<span class="text-white text-xs">⏳</span>
							</div>
						</div>
						<div
							class="flex-1 bg-yellow-50 dark:bg-yellow-900/20 rounded-lg p-3 border border-yellow-200 dark:border-yellow-800"
						>
							<div class="flex items-center justify-between">
								<div>
									<div class="text-sm font-semibold text-gray-900 dark:text-white">
										{workflow?.incharge || booking.approver?.name || 'Chờ duyệt'}
									</div>
									<div class="text-xs text-gray-500 dark:text-gray-400">
										{workflow?.incharge_email || booking.approver?.email || 'admin@cmcglobal.vn'}
									</div>
									<div class="text-xs text-gray-400 mt-0.5">
										{workflow?.incharge_role || booking.approver?.role || 'Admin'}
									</div>
								</div>
								<span
									class="px-2 py-1 bg-yellow-100 dark:bg-yellow-800 text-yellow-700 dark:text-yellow-300 text-xs rounded-full"
								>
									Đang xử lý
								</span>
							</div>
						</div>
					</div>

					<!-- Step 4-5: Pending -->
					<div class="flex items-center gap-3 opacity-50">
						<div
							class="w-8 h-8 rounded-full bg-gray-100 dark:bg-gray-700 flex items-center justify-center"
						>
							<span class="text-gray-400">→</span>
						</div>
						<div class="flex-1">
							<div class="text-sm font-medium text-gray-500">Admin duyệt & Gửi Calendar</div>
							<div class="text-xs text-gray-400">Chưa bắt đầu</div>
						</div>
					</div>
				</div>

				<!-- Next Step -->
				<div class="mt-4 p-3 bg-gray-50 dark:bg-gray-700/50 rounded-lg flex items-center gap-2">
					<span class="text-gray-500">➡️</span>
					<span class="text-sm text-gray-600 dark:text-gray-400">
						<strong class="text-gray-900 dark:text-white">Next:</strong>
						{workflow?.next_step || 'Admin duyệt booking → Gửi calendar invite cho người tham dự'}
					</span>
				</div>
			</div>

			<!-- Action Buttons -->
			{#if booking.status === 'pending' && (onApprove || onReject)}
				<div class="border-t border-gray-200 dark:border-gray-700 pt-4 flex gap-3">
					<button
						on:click={handleApprove}
						class="flex-1 px-4 py-2.5 bg-green-500 hover:bg-green-600 text-white rounded-lg font-medium text-sm transition flex items-center justify-center gap-2 shadow-sm"
					>
						<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path
								stroke-linecap="round"
								stroke-linejoin="round"
								stroke-width="2"
								d="M5 13l4 4L19 7"
							/>
						</svg>
						Duyệt đặt phòng
					</button>
					<button
						on:click={handleReject}
						class="flex-1 px-4 py-2.5 bg-white dark:bg-gray-700 border border-gray-300 dark:border-gray-600 hover:bg-red-50 dark:hover:bg-red-900/20 text-gray-700 dark:text-gray-300 rounded-lg font-medium text-sm transition flex items-center justify-center gap-2"
					>
						<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path
								stroke-linecap="round"
								stroke-linejoin="round"
								stroke-width="2"
								d="M6 18L18 6M6 6l12 12"
							/>
						</svg>
						Từ chối
					</button>
				</div>
			{/if}
		</div>
	</div>
{/if}

<style>
	.meeting-card {
		max-width: 500px;
	}

	.capitalize {
		text-transform: capitalize;
	}
</style>
