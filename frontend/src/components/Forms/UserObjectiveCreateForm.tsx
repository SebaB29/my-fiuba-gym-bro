import React, { useState, useEffect } from "react";
import { ModalSuccess } from "../ModalSuccess";
import { ModalConfirm } from "../ModalConfirm";
import { useAuth } from '../../auth/AuthProvider';
import { todayLocalISO } from '../../utils/date';
import { API_BASE_URL } from '../../config/api';
import { WEIGHT_OBJECTIVE_ACTIVITIES } from '../../utils/objectives';

interface Props {
	setOpenForm: (value: boolean) => void;
	onNewUserObjective: () => void;
}

export const UserObjectiveCreateForm = ({ setOpenForm, onNewUserObjective }: Props) => {
	const auth = useAuth();
	const user_id = auth.getUserId();

	const [objectiveCategory, setObjectiveCategory] = useState('');
	const [targetWeight, setTargetWeight] = useState('');
	const [endDate, setEndDate] = useState('');
	const [errorMessage, setErrorMessage] = useState('');
	const [showSuccessModal, setShowSuccessModal] = useState(false);
	const [showConfirmModal, setShowConfirmModal] = useState(false);
	const [existingObjective, setExistingObjective] = useState(false);

	useEffect(() => {
		// Check if user already has an objective
		fetch(`${API_BASE_URL}/user-objectives/${user_id}`, {
			method: 'GET',
			headers: {
				'Content-Type': 'application/json',
			},
		})
		.then(response => {
			if (response.ok) {
				response.json().then(data => {
					setExistingObjective(Array.isArray(data) ? data.length > 0 : !!data);
				});
			}
		})
		.catch(error => console.error('Error checking existing objectives:', error));
	}, [user_id]);

	function closeForm() {
		setOpenForm(false);
	}

	function handleCloseAll() {
		setShowSuccessModal(false);
		closeForm();
	}

	async function createUserObjective() {
		setErrorMessage('');
		try {
			const response = await fetch(`${API_BASE_URL}/user-objectives/${user_id}`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({
					activity: objectiveCategory,
					target_weight: Number(targetWeight),
					end_date: endDate,
				}),
			});
			if (response.ok) {
				setShowSuccessModal(true);
				onNewUserObjective();
			} else {
				const data = await response.json().catch(() => null);
				setErrorMessage(typeof data?.detail === 'string' ? data.detail : 'Revisá los datos ingresados');
			}
		} catch (error) {
			console.error("Error al realizar la solicitud:", error);
			setErrorMessage('No se pudo conectar con el servidor');
		}
	}

	function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
		event.preventDefault();
		if (existingObjective) {
			setShowConfirmModal(true);
		} else {
			createUserObjective();
		}
	}

	return (
		<>
			<div className="relative z-60">
				<div className="fixed inset-0 z-50 bg-gray-500 bg-opacity-75 transition-opacity"></div>
				<div className="fixed inset-0 z-50 w-screen overflow-y-auto flex justify-center items-center">
					<form onSubmit={handleSubmit} className="bg-white shadow-md rounded-lg xl:w-2/4 p-10">
						<div className="mb-4">
							<label className="text-start block text-gray-700 text-lg font-bold mb-2" htmlFor="category">
								Actividad
							</label>
							<select
								value={objectiveCategory}
								onChange={(e) => setObjectiveCategory(e.target.value)}
								className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
								id="category"
								required>
								<option value="" disabled>Selecciona una actividad</option>
								{WEIGHT_OBJECTIVE_ACTIVITIES.map((activity) => (
									<option key={activity} value={activity}>
										{activity}
									</option>
								))}
							</select>
						</div>
						<div className="mb-4">
							<label className="text-start block text-gray-700 text-lg font-bold mb-2" htmlFor="target-weight">
								Peso objetivo (kg)
							</label>
							<input
								value={targetWeight}
								onChange={(e) => setTargetWeight(e.target.value)}
								className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
								id="target-weight"
								type="number"
								step="0.1"
								min="25"
								max="300"
								placeholder="ej. 75"
								required />
							<p className="text-start text-sm text-gray-500 mt-1">
								Tu peso de partida es tu última medición en Mi Salud.
							</p>
						</div>
						<div className="mb-4">
							<label className="text-start block text-gray-700 text-lg font-bold mb-2" htmlFor="end-date">
								Fecha de finalización
							</label>
							<input
								value={endDate}
								onChange={(e: React.ChangeEvent<HTMLInputElement>) => setEndDate(e.target.value)}
								className="shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline"
								id="end-date"
								type="date"
								min={todayLocalISO()}
								required />
						</div>
						{errorMessage && <p className="text-red-600 text-start mb-4">{errorMessage}</p>}
						<div className="flex items-center justify-end">
							<button onClick={closeForm} className="bg-slate-200 hover:bg-slate-300 text-slate-700 text-center font-semibold mr-4 py-2 px-4 rounded focus:outline-none focus:shadow-outline" type="button">
								Cerrar
							</button>
							<button type="submit" className="bg-slate-700 hover:bg-slate-800 text-white text-center font-semibold py-2 px-4 rounded focus:outline-none focus:shadow-outline">
								Crear
							</button>
						</div>
					</form>
				</div>
			</div>

			{showSuccessModal &&
				<ModalSuccess title="¡Creado con éxito!" description="El objetivo ha sido cargado con éxito" route="/user-objectives" button="Ir a mis objetivos" onClose={handleCloseAll} />
			}

			{showConfirmModal && (
				<ModalConfirm
					title="Confirmar nuevo objetivo"
					description="Ya tenés un objetivo activo. Al crear uno nuevo, el objetivo actual será reemplazado. ¿Querés continuar?"
					onConfirm={() => {
						setShowConfirmModal(false);
						createUserObjective();
					}}
					onCancel={() => setShowConfirmModal(false)}
				/>
			)}
		</>
	)
}
