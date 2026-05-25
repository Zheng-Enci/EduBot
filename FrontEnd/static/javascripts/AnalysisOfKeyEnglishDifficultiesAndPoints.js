async function checkToken(backend_domain_name, token) {
    const formData = new URLSearchParams();
    formData.append('token', token);

    try {
        const response = await fetch(backend_domain_name + '/analysis_of_key_english_difficulties_and_points/check_token', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/x-www-form-urlencoded',
        },
        body: formData
        });
        const data = await response.json();
        if (data.TF === 'T') {
            return data.username;
        } else {
            return null;
        }
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}

async function getAnalysisOfKeyEnglishDifficultiesAndPoints(backend_domain_name, token, text) {
    const formData = new URLSearchParams();
    formData.append('token', token);
    formData.append('user_input', text);

    if (text === '' || text === null) {
        return 'Please enter text';
    }
    try {
        const response = await fetch(backend_domain_name + '/analysis_of_key_english_difficulties_and_points/get_analysis_of_key_english_difficulties_and_points', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/x-www-form-urlencoded',
            },
            body: formData
        })
        const data = await response.json();
        return data.ai_output;
    } catch (error) {
        console.error('Error:', error);
        return null;
    }
}