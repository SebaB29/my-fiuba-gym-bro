import { useState, useEffect } from "react";
import { ModalSuccess } from "../ModalSuccess";
import { useAuth } from '../../auth/AuthProvider';
import { UserHealthDataEntry } from '../ItemsList/UserHealthDataList'
import { todayLocalISO } from '../../utils/date';
import { API_BASE_URL } from '../../config/api';

interface Props {
	setOpenForm: (value: boolean) => void;
	onNewUserHealthData: () => void;
}

const fieldClass = "shadow appearance-none border rounded w-full py-2 px-3 text-gray-700 leading-tight focus:outline-none focus:shadow-outline";
const labelClass = "block text-gray-700 text-sm font-bold mb-2";

export const UserHealthDataCreateForm = ({ setOpenForm, onNewUserHealthData }: Props) => {
	const auth = useAuth();
	const user_id = auth.getUserId();

	const [lastUserHealthData, setLastUserHealthData] = useState<UserHealthDataEntry | null>(null);
	const [weight, setWeight] = useState('');
	const [height, setHeight] = useState('');
	const [date, setDatetime] = useState(todayLocalISO());
	const [error, setError] = useState<string | null>(null);
	const [showSuccessModal, setShowSuccessModal] = useState(false);

	useEffect(() => {
		fetch(`${API_BASE_URL}/user-health-data/${user_id}/last`)
			.then(response => (response.ok ? response.json() : null))
			.then(data => setLastUserHealthData(data))
			.catch(() => setLastUserHealthData(null));
	}, []);

	// Height rarely changes, so start from the last known value. It stays editable.
	useEffect(() => {
		if (lastUserHealthData?.height) {
			setHeight(lastUserHealthData.height.toString());
		}
	}, [lastUserHealthData]);

	function closeForm() {
		setOpenForm(false);
	}
	function handleCloseAll() {
		setShowSuccessModal(false);
		closeForm();
	}

	async function createUserHealthData() {
		setError(null);
		try {
			const response = await fetch(`${API_BASE_URL}/user-health-data/${user_id}`, {
				method: 'POST',
				headers: {
					'Content-Type': 'application/json',
				},
				body: JSON.stringify({
					weight: Number(weight),
					height: Number(height),
					date,
				}),
			});

			if (response.ok) {
				setShowSuccessModal(true);
				onNewUserHealthData();
			} else {
				const body = await response.json().catch(() => null);
				setError(typeof body?.detail === 'string' ? body.detail : 'No se pudieron guardar los datos.');
			}
		} catch (err) {
			console.error("Error al realizar la solicitud:", err);
			setError('No se pudo conectar con el servidor.');
		}
	}

	function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
		event.preventDefault();
		createUserHealthData();
	}

	return (
		<>
			<div className="relative z-60">
				<div className="fixed inset-0 z-50 bg-gray-500 bg-opacity-75 transition-opacity"></div>
				<div className="fixed inset-0 z-50 w-screen overflow-y-auto flex justify-center items-center">
					<form onSubmit={handleSubmit} className="bg-white shadow-md rounded-lg xl:w-2/4 p-10">
						<h2 className="text-xl font-semibold text-slate-700 mb-6">Cargar datos de salud</h2>

						<div className="mb-4">
							<label className={labelClass} htmlFor="weight">Peso [kg]</label>
							<input
								type="number"
								step="0.1"
								id="weight"
								value={weight}
								onChange={(e) => setWeight(e.target.value)}
								className={fieldClass}
								placeholder="ej. 70.5"
								min={25}
								max={300}
								required
							/>
						</div>

						<div className="mb-4">
							<label className={labelClass} htmlFor="height">Altura [cm]</label>
							<input
								type="number"
								step="0.5"
								id="height"
								value={height}
								onChange={(e) => setHeight(e.target.value)}
								className={fieldClass}
								placeholder="ej. 175"
								min={100}
								max={250}
								required
							/>
						</div>

						<div className="mb-4">
							<label className={labelClass} htmlFor="date">Fecha</label>
							<input
								type="date"
								id="date"
								value={date}
								onChange={(e) => setDatetime(e.target.value)}
								max={todayLocalISO()}
								className={fieldClass}
								required
							/>
						</div>

						{error && <p className="text-red-700 bg-red-50 rounded p-3 mb-4 text-sm">{error}</p>}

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
				<ModalSuccess title="¡Guardado!" description="Tus datos de salud se actualizaron." route="/user-health-data" button="Aceptar" onClose={handleCloseAll} />
			}
		</>
	)
}
