import React, { useState } from "react";
import { ModalSuccess } from "../ModalSuccess";
import { useAuth } from '../../auth/AuthProvider';
import { UserObjectiveEntry } from '../ItemsList/UserObjectivesList';
import { API_BASE_URL } from '../../config/api';
import { WEIGHT_OBJECTIVE_ACTIVITIES } from '../../utils/objectives';

interface Props {
	setOpenForm: (value: boolean) => void;
	userObjective: UserObjectiveEntry;
	onUserObjectiveEdited: (id: number) => void;
}

export const UserObjectiveEditForm = ({ setOpenForm, userObjective, onUserObjectiveEdited }: Props) => {
	const auth = useAuth();
	const user_id = auth.getUserId();

	const [objectiveCategory, setObjectiveCategory] = useState(userObjective.activity);
	const [targetWeight, setTargetWeight] = useState(userObjective.target_weight.toString());
	// The API sends a date-time; only the date part is editable.
	const [endDate, setEndDate] = useState(userObjective.end_date.slice(0, 10));
	const [errorMessage, setErrorMessage] = useState('');
	const [showSuccessModal, setShowSuccessModal] = useState(false);

	function closeForm() {
		setOpenForm(false);
	}
	function handleCloseAll() {
		setShowSuccessModal(false);
		closeForm();
	}

	async function updateUserObjective() {
		setErrorMessage('');
		try {
			const response = await fetch(`${API_BASE_URL}/user-objectives/${user_id}/${userObjective.id}`, {
				method: 'PUT',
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
				onUserObjectiveEdited(userObjective.id);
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
		updateUserObjective();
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
								required />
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
								required />
						</div>
						{errorMessage && <p className="text-red-600 text-start mb-4">{errorMessage}</p>}
						<div className="flex items-center justify-end">
							<button onClick={closeForm} className="bg-slate-200 hover:bg-slate-300 text-slate-700 text-center font-semibold mr-4 py-2 px-4 rounded focus:outline-none focus:shadow-outline" type="button">
								Cerrar
							</button>
							<button type="submit" className="bg-slate-700 hover:bg-slate-800 text-white text-center font-semibold py-2 px-4 rounded focus:outline-none focus:shadow-outline">
								Guardar
							</button>
						</div>
					</form>
				</div>
			</div>

			{showSuccessModal &&
				<ModalSuccess
					title="¡Actualizado con éxito!"
					description="El objetivo ha sido actualizado correctamente"
					route="/user-objectives"
					button="Volver a mis objetivos"
					onClose={handleCloseAll}
				/>
			}
		</>
	)
}
