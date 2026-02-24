<script>
	import { onMount, onDestroy } from 'svelte';
	import { writable } from 'svelte/store';

	export let booking = null;
	export let workflow = null;

	const WORKFLOW_STEPS = [
		{ id: 'search', label: 'Tìm phòng', icon: '🔍' },
		{ id: 'book', label: 'Đặt phòng', icon: '📅' },
		{ id: 'pending', label: 'Chờ duyệt', icon: '⏳' },
		{ id: 'approved', label: 'Admin duyệt', icon: '✅' },
		{ id: 'calendar', label: 'Gửi Calendar', icon: '📧' }
	];

	function getStepStatus(stepId) {
		if (!workflow) return 'pending';

		const currentStep = workflow.current_step;
		const stepOrder = ['search', 'book', 'pending', 'approved', 'calendar'];
		const currentIndex = stepOrder.indexOf(currentStep);
		const stepIndex = stepOrder.indexOf(stepId);

		if (stepIndex < currentIndex) return 'completed';
		if (stepIndex === currentIndex) return 'in_progress';
		return 'pending';
	}

	function formatDate(dateStr) {
		if (!dateStr) return '';
		const [year, month, day] = dateStr.split('-');
		return `${day}/${month}/${year}`;
	}

	$: currentWorkflow =
		workflow ||
		(booking
			? {
					current_step:
						booking.status === 'approved'
							? 'approved'
							: booking.status === 'pending'
								? 'pending'
								: booking.status === 'completed'
									? 'calendar'
									: 'book',
					incharge: booking.approver?.name || 'N/A',
					incharge_email: booking.approver?.email || 'N/A'
				}
			: null);
</script>

{#if booking || workflow}
	<div
		class="workflow-card bg-white dark:bg-gray-800 rounded-lg shadow-md p-4 mt-4 border border-gray-200 dark:border-gray-700"
	>
		<h3 class="text-lg font-semibold text-gray-800 dark:text-white mb-4 flex items-center gap-2">
			<span>📊</span>
			<span>Trạng thái đặt phòng</span>
		</h3>

		<!-- Booking Summary -->
		{#if booking}
			<div class="bg-blue-50 dark:bg-blue-900/30 rounded-lg p-3 mb-4">
				<div class="grid grid-cols-2 gap-2 text-sm">
					<div>
						<span class="text-gray-500">Mã booking:</span>
						<span class="font-mono font-medium text-blue-600 dark:text-blue-400 ml-1"
							>{booking.id}</span
						>
					</div>
					<div>
						<span class="text-gray-500">Trạng thái:</span>
						<span
							class="ml-1 {booking.status === 'approved'
								? 'text-green-600'
								: booking.status === 'rejected'
									? 'text-red-600'
									: 'text-yellow-600'}"
						>
							{booking.status === 'approved'
								? '✅ Đã duyệt'
								: booking.status === 'rejected'
									? '❌ Từ chối'
									: '⏳ Chờ duyệt'}
						</span>
					</div>
					<div class="col-span-2">
						<span class="text-gray-500">Thời gian:</span>
						<span class="ml-1"
							>{formatDate(booking.date)} | {booking.start_time} - {booking.end_time}</span
						>
					</div>
					<div class="col-span-2">
						<span class="text-gray-500">Phòng:</span>
						<span class="ml-1">{booking.room_name} ({booking.room_code})</span>
					</div>
				</div>
			</div>
		{/if}

		<!-- Workflow Steps -->
		<div class="space-y-3">
			{#each WORKFLOW_STEPS as step, index}
				{@const status = getStepStatus(step.id)}
				<div class="flex items-center gap-3">
					<!-- Step Icon -->
					<div
						class="w-8 h-8 rounded-full flex items-center justify-center text-sm
						{status === 'completed'
							? 'bg-green-100 text-green-600 dark:bg-green-900 dark:text-green-400'
							: status === 'in_progress'
								? 'bg-yellow-100 text-yellow-600 dark:bg-yellow-900 dark:text-yellow-400 animate-pulse'
								: 'bg-gray-100 text-gray-400 dark:bg-gray-700 dark:text-gray-500'}"
					>
						{#if status === 'completed'}
							<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path
									stroke-linecap="round"
									stroke-linejoin="round"
									stroke-width="2"
									d="M5 13l4 4L19 7"
								/>
							</svg>
						{:else}
							{step.icon}
						{/if}
					</div>

					<!-- Step Content -->
					<div class="flex-1">
						<div
							class="text-sm font-medium {status === 'in_progress'
								? 'text-yellow-600 dark:text-yellow-400'
								: status === 'completed'
									? 'text-green-600 dark:text-green-400'
									: 'text-gray-500 dark:text-gray-400'}"
						>
							{step.label}
						</div>

						<!-- Incharge info for pending step -->
						{#if step.id === 'pending' && currentWorkflow?.incharge}
							<div class="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
								👤 Incharge: <span class="font-medium">{currentWorkflow.incharge}</span>
								{#if currentWorkflow.incharge_email}
									<span class="text-gray-400">({currentWorkflow.incharge_email})</span>
								{/if}
							</div>
						{/if}
					</div>

					<!-- Arrow -->
					{#if index < WORKFLOW_STEPS.length - 1}
						<div class="text-gray-300 dark:text-gray-600">
							<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path
									stroke-linecap="round"
									stroke-linejoin="round"
									stroke-width="2"
									d="M9 5l7 7-7 7"
								/>
							</svg>
						</div>
					{/if}
				</div>
			{/each}
		</div>

		<!-- Next Step -->
		{#if currentWorkflow?.next_step}
			<div class="mt-4 pt-3 border-t border-gray-200 dark:border-gray-700">
				<div class="flex items-center gap-2 text-sm">
					<span class="text-gray-500">➡️ Next step:</span>
					<span class="font-medium text-blue-600 dark:text-blue-400"
						>{currentWorkflow.next_step}</span
					>
				</div>
			</div>
		{/if}
	</div>
{/if}

<style>
	.workflow-card {
		max-width: 400px;
	}

	@keyframes pulse {
		0%,
		100% {
			opacity: 1;
		}
		50% {
			opacity: 0.5;
		}
	}

	.animate-pulse {
		animation: pulse 2s cubic-bezier(0.4, 0, 0.6, 1) infinite;
	}
</style>
