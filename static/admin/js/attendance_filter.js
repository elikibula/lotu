(function($) {
    'use strict';
    
    $(document).ready(function() {
        console.log('Attendance filter script loaded');
        
        // Get the valenilotu select field
        const valenilotuSelect = $('#id_valenilotu');
        
        if (!valenilotuSelect.length) {
            console.log('Valenilotu select not found');
            return;
        }
        
        console.log('Valenilotu select found');
        
        // Function to update member dropdowns in inlines
        function updateMemberDropdowns(valenilotuId) {
            console.log('Updating member dropdowns for valenilotu:', valenilotuId);
            
            if (!valenilotuId) {
                console.log('No valenilotu selected');
                return;
            }
            
            // Find all member select fields in attendance record inlines
            const memberSelects = $('select[name*="attendance_records"][name*="member"]');
            console.log('Found member selects:', memberSelects.length);
            
            memberSelects.each(function() {
                const memberSelect = $(this);
                const currentValue = memberSelect.val();
                
                console.log('Fetching members for church:', valenilotuId);
                
                // Get members for this church via AJAX
                $.ajax({
                    url: '/admin/datahub/attendancesession/get-members/' + valenilotuId + '/',
                    method: 'GET',
                    success: function(members) {
                        console.log('Received members:', members.length);
                        
                        // Clear and rebuild options
                        memberSelect.empty();
                        memberSelect.append('<option value="">---------</option>');
                        
                        members.forEach(function(member) {
                            const displayName = member.yaca_ni_vavakoso + ' ' + 
                                              (member.yaca_ni_vuvale || '');
                            const option = $('<option></option>')
                                .attr('value', member.id)
                                .text(displayName);
                            
                            // Restore selection if it was previously selected
                            if (member.id == currentValue) {
                                option.prop('selected', true);
                            }
                            
                            memberSelect.append(option);
                        });
                        
                        console.log('Member dropdown updated');
                    },
                    error: function(xhr, status, error) {
                        console.error('Failed to load members:', error);
                        console.error('Status:', status);
                        console.error('Response:', xhr.responseText);
                    }
                });
            });
        }
        
        // Update on valenilotu change
        valenilotuSelect.on('change', function() {
            const valenilotuId = $(this).val();
            console.log('Valenilotu changed to:', valenilotuId);
            updateMemberDropdowns(valenilotuId);
        });
        
        // Initial load - if valenilotu is already selected
        const initialValenilotu = valenilotuSelect.val();
        if (initialValenilotu) {
            console.log('Initial valenilotu:', initialValenilotu);
            updateMemberDropdowns(initialValenilotu);
        }
        
        // Handle dynamically added inline rows
        $(document).on('formset:added', function(event, $row, formsetName) {
            console.log('Formset added:', formsetName);
            if (formsetName === 'attendance_records') {
                const valenilotuId = valenilotuSelect.val();
                if (valenilotuId) {
                    setTimeout(function() {
                        updateMemberDropdowns(valenilotuId);
                    }, 100);
                }
            }
        });
    });
})(django.jQuery || jQuery);