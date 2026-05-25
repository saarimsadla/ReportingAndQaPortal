<!DOCTYPE html>
<html lang="en">
	 
	<head>
		<meta charset="UTF-8">
		<meta name="viewport" content="width=device-width, initial-scale=1.0">
		<title>Login Page</title>
		<link rel="icon" href="images/favicon.ico" type="image/x-icon">
		<link rel="stylesheet" href="https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/css/bootstrap.min.css">
		<style>
				body {
					margin: 0;
					padding: 0;
					min-height: 100vh;
					background-image: url('images/background-image.png');
					background-size: cover;
					background-position: center;
					display: flex;
					align-items: center;
					justify-content: center;
				}
		 
				.container {
					width: 100%;
					max-width: 400px;
					/* Set a maximum width for the container if needed */
					background-color: rgba(255, 255, 255, 0.8);
					/* Add a semi-transparent background color for better text visibility */
					padding: 20px;
					border-radius: 10px;
				}
		 
				.card-title,
				.form-group label {
					color: #000 !important;
				}
		 
				.typing-effect {
					color: #1A237E;
					/* Change the color to #ccddee */
					font-family: 'American Typewriter', American Typewriter, serif;
					/* Use Arial Black font */
				}
		</style>
	</head>
	 
	<body>
		<div class="container">
			<div class="card mx-auto">
				<div class="card-body">
					<div class="container text-center mb-3">
						<img id="logo" src="images/logo.png" alt="Company Logo" class="img-fluid rounded">
					</div>
					<div class="text-center">
						<h2 class="card-title">
							<span class="typing-effect"></span>
						</h2>
					</div>
					
					<div id="init-status-container" style="display: none; margin-bottom: 20px;">
						<h6 id="init-status-text" class="text-center text-primary font-weight-bold">System Initializing... 0%</h6>
						<div class="progress" style="height: 20px;">
							<div id="init-progress-bar" class="progress-bar progress-bar-striped progress-bar-animated font-weight-bold" role="progressbar" style="width: 0%;" aria-valuenow="0" aria-valuemin="0" aria-valuemax="100">0%</div>
						</div>
						<small class="form-text text-muted text-center mt-1">Please wait while database loads.</small>
					</div>
					
					<form action="./configs/authenticate.php" method="post">
						<div class="form-group">
							<label for="username">Username:</label>
							<input type="text" class="form-control" id="username" name="username" required>
						</div>
						<div class="form-group">
							<label for="password">Password:</label>
							<input type="password" class="form-control" id="password" name="password" required>
						</div>
						<button type="submit" class="btn btn-primary btn-block">Login</button>
					</form>
				</div>
			</div>
		</div>
		 
		<script src="https://code.jquery.com/jquery-3.5.1.slim.min.js"></script>
		<script src="https://cdn.jsdelivr.net/npm/popper.js@1.16.1/dist/umd/popper.min.js"></script>
		<script src="https://maxcdn.bootstrapcdn.com/bootstrap/4.5.2/js/bootstrap.min.js"></script>
		<script src="https://cdn.jsdelivr.net/npm/typed.js@2.0.12"></script>
		<script>
				document.addEventListener('DOMContentLoaded', function () {
					var options = {
						strings: ['HERS Portal'],
						typeSpeed: 80,
						backSpeed: 60,
						showCursor: false,
						loop: false
					};
		 
					var typed = new Typed('.typing-effect', options);
		 
					// System Initialization Polling
					const statusContainer = document.getElementById('init-status-container');
					const progressBar = document.getElementById('init-progress-bar');
					const statusText = document.getElementById('init-status-text');

					function checkStatus() {
						fetch('configs/init_status.php')
							.then(response => response.json())
							.then(data => {
								if (!data.is_completed) {
									statusContainer.style.display = 'block';
									progressBar.style.width = data.percentage + '%';
									progressBar.textContent = data.percentage + '%';
									progressBar.setAttribute('aria-valuenow', data.percentage);
									statusText.textContent = `System Initializing... ${data.percentage}%`;
									setTimeout(checkStatus, 2000);
								} else {
									progressBar.style.width = '100%';
									progressBar.textContent = '100%';
									progressBar.classList.remove('progress-bar-animated', 'progress-bar-striped');
									progressBar.classList.add('bg-success');
									statusText.textContent = 'System Ready!';
									statusText.classList.replace('text-primary', 'text-success');
									setTimeout(() => {
										statusContainer.style.display = 'none';
									}, 3000);
								}
							})
							.catch(err => {
								console.error('Error fetching status:', err);
								setTimeout(checkStatus, 5000);
							});
					}

					// Start polling
					checkStatus();
				});
		</script>
	</body>
 
</html>

