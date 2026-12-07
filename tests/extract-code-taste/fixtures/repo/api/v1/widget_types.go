package v1

import metav1 "k8s.io/apimachinery/pkg/apis/meta/v1"

// PullPolicy says when to pull an image.
// +kubebuilder:validation:Enum=Always;IfNotPresent;Never
type PullPolicy string

// WidgetSpec is the desired state of a Widget.
type WidgetSpec struct {
	// PullPolicy says when to pull.
	// +optional
	PullPolicy PullPolicy `json:"pullPolicy,omitempty"`
	// Replicas is the desired count.
	// +optional
	Replicas *int32 `json:"replicas,omitempty"`
	// Ports to expose.
	Ports []Port `json:"ports"`
	Paused bool `json:"paused,omitempty"`
}

// Port is a named port.
type Port struct {
	// Name of the port.
	Name string `json:"name"`
	// ContainerPort is the port number.
	ContainerPort int32 `json:"containerPort"`
}

// +kubebuilder:object:root=true
// +kubebuilder:subresource:status

// Widget is a widget.
type Widget struct {
	metav1.TypeMeta   `json:",inline"`
	metav1.ObjectMeta `json:"metadata,omitempty"`

	Spec   WidgetSpec   `json:"spec,omitempty"`
	Status WidgetStatus `json:"status,omitempty"`
}

// WidgetStatus is the observed state.
type WidgetStatus struct {
	// Conditions of the widget.
	Conditions []metav1.Condition `json:"conditions,omitempty"`
}
